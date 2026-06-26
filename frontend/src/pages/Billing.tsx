import { useQuery, useMutation } from '@tanstack/react-query'
import api from '../services/api'
import toast from 'react-hot-toast'
import { Check } from 'lucide-react'

const PLANS = [
  {
    id: 'free',
    name: 'Free',
    price: 0,
    features: ['100 executions/month', '5 workflows', 'Basic AI nodes', 'Community support'],
  },
  {
    id: 'starter',
    name: 'Starter',
    price: 99,
    features: ['1,000 executions/month', '25 workflows', 'All AI nodes', 'Email support', 'Webhooks'],
  },
  {
    id: 'pro',
    name: 'Pro',
    price: 499,
    popular: true,
    features: ['10,000 executions/month', 'Unlimited workflows', 'All AI nodes', 'Priority support', 'Custom integrations', 'Team access'],
  },
  {
    id: 'enterprise',
    name: 'Enterprise',
    price: 999,
    features: ['100,000 executions/month', 'Unlimited everything', 'Dedicated support', 'SLA guarantee', 'Custom models', 'On-premise option'],
  },
]

export default function Billing() {
  const { data: subscription } = useQuery({
    queryKey: ['subscription'],
    queryFn: () => api.get('/billing/subscription').then((r) => r.data),
  })

  const checkoutMutation = useMutation({
    mutationFn: (plan: string) => api.post(`/billing/checkout?plan=${plan}`),
    onSuccess: (res) => {
      window.location.href = res.data.checkout_url
    },
    onError: () => {
      toast.error('Failed to create checkout session')
    },
  })

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Billing & Plans</h1>
        <p className="text-gray-600 mt-1">Choose the plan that fits your automation needs</p>
      </div>

      {subscription && (
        <div className="bg-white rounded-xl border p-6 mb-8">
          <h3 className="text-sm font-medium text-gray-500 mb-2">Current Usage</h3>
          <div className="flex items-center gap-8">
            <div>
              <p className="text-2xl font-bold text-gray-900 capitalize">{subscription.plan} Plan</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Executions this month</p>
              <div className="flex items-center gap-2">
                <div className="flex-1 h-2 bg-gray-200 rounded-full w-48">
                  <div
                    className="h-2 bg-brand-600 rounded-full"
                    style={{
                      width: `${Math.min((subscription.executions_used / subscription.executions_limit) * 100, 100)}%`,
                    }}
                  />
                </div>
                <span className="text-sm text-gray-600">
                  {subscription.executions_used}/{subscription.executions_limit}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        {PLANS.map((plan) => (
          <div
            key={plan.id}
            className={`bg-white rounded-xl border-2 p-6 relative ${
              plan.popular ? 'border-brand-500 shadow-lg' : 'border-gray-200'
            }`}
          >
            {plan.popular && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                <span className="bg-brand-600 text-white text-xs px-3 py-1 rounded-full">
                  Most Popular
                </span>
              </div>
            )}

            <h3 className="text-lg font-semibold text-gray-900">{plan.name}</h3>
            <div className="mt-4 mb-6">
              <span className="text-4xl font-bold text-gray-900">${plan.price}</span>
              <span className="text-gray-500">/mo</span>
            </div>

            <ul className="space-y-3 mb-6">
              {plan.features.map((feature) => (
                <li key={feature} className="flex items-center gap-2 text-sm text-gray-600">
                  <Check className="w-4 h-4 text-green-500 flex-shrink-0" />
                  {feature}
                </li>
              ))}
            </ul>

            <button
              onClick={() => plan.id !== 'free' && checkoutMutation.mutate(plan.id)}
              disabled={subscription?.plan === plan.id}
              className={`w-full py-2 px-4 rounded-lg font-medium text-sm transition-colors ${
                subscription?.plan === plan.id
                  ? 'bg-gray-100 text-gray-500 cursor-not-allowed'
                  : plan.popular
                  ? 'bg-brand-600 text-white hover:bg-brand-700'
                  : 'border border-gray-300 text-gray-700 hover:bg-gray-50'
              }`}
            >
              {subscription?.plan === plan.id ? 'Current Plan' : plan.price === 0 ? 'Free Forever' : 'Upgrade'}
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}
