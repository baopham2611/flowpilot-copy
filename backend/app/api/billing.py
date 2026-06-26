import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.billing import Subscription

router = APIRouter(prefix="/billing", tags=["billing"])
settings = get_settings()

PLANS = {
    "free": {"price": 0, "executions": 100, "name": "Free"},
    "starter": {"price": 99, "executions": 1000, "name": "Starter"},
    "pro": {"price": 499, "executions": 10000, "name": "Pro"},
    "enterprise": {"price": 999, "executions": 100000, "name": "Enterprise"},
}


@router.get("/plans")
def get_plans():
    return PLANS


@router.get("/subscription")
def get_subscription(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sub = db.query(Subscription).filter(Subscription.user_id == user.id).first()
    if not sub:
        return {"plan": "free", "status": "active", "executions_used": 0, "executions_limit": 100}
    return {
        "plan": sub.plan,
        "status": sub.status,
        "executions_used": sub.monthly_executions_used,
        "executions_limit": sub.monthly_executions_limit,
        "current_period_end": sub.current_period_end.isoformat() if sub.current_period_end else None,
    }


@router.post("/checkout")
def create_checkout(plan: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if plan not in PLANS or plan == "free":
        raise HTTPException(status_code=400, detail="Invalid plan")

    stripe.api_key = settings.STRIPE_SECRET_KEY

    price_map = {
        "starter": settings.STRIPE_PRICE_STARTER,
        "pro": settings.STRIPE_PRICE_PRO,
        "enterprise": settings.STRIPE_PRICE_ENTERPRISE,
    }

    if not user.stripe_customer_id:
        customer = stripe.Customer.create(email=user.email, name=user.full_name)
        user.stripe_customer_id = customer.id
        db.commit()

    session = stripe.checkout.Session.create(
        customer=user.stripe_customer_id,
        mode="subscription",
        line_items=[{"price": price_map[plan], "quantity": 1}],
        success_url=f"{settings.FRONTEND_URL}/billing?success=true",
        cancel_url=f"{settings.FRONTEND_URL}/billing?canceled=true",
        metadata={"user_id": user.id, "plan": plan},
    )

    return {"checkout_url": session.url}


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except (ValueError, stripe.error.SignatureVerificationError):
        raise HTTPException(status_code=400, detail="Invalid webhook")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        user_id = session["metadata"]["user_id"]
        plan = session["metadata"]["plan"]

        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.plan = plan
            sub = db.query(Subscription).filter(Subscription.user_id == user_id).first()
            if sub:
                sub.plan = plan
                sub.stripe_subscription_id = session.get("subscription")
                sub.monthly_executions_limit = PLANS[plan]["executions"]
            db.commit()

    elif event["type"] == "customer.subscription.deleted":
        subscription = event["data"]["object"]
        sub = db.query(Subscription).filter(Subscription.stripe_subscription_id == subscription["id"]).first()
        if sub:
            sub.plan = "free"
            sub.status = "canceled"
            sub.monthly_executions_limit = 100
            user = db.query(User).filter(User.id == sub.user_id).first()
            if user:
                user.plan = "free"
            db.commit()

    return {"status": "ok"}
