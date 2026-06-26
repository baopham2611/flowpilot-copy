import json
import re
import httpx
import anthropic
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI
from app.core.config import get_settings

settings = get_settings()

NODE_HANDLERS = {}


def node_handler(node_type: str):
    def decorator(func):
        NODE_HANDLERS[node_type] = func
        return func
    return decorator


def execute_node(node, context: dict) -> dict:
    handler = NODE_HANDLERS.get(node.node_type)
    if not handler:
        raise ValueError(f"Unknown node type: {node.node_type}")
    return handler(node.config, context)


@node_handler("input")
def handle_input(config: dict, context: dict) -> dict:
    input_data = context.get("input", {})
    if isinstance(input_data, dict):
        message = input_data.get("question", input_data.get("message", json.dumps(input_data)))
    else:
        message = str(input_data)
    return {"output": message, "tokens_used": 0}


@node_handler("output")
def handle_output(config: dict, context: dict) -> dict:
    template = config.get("template", "{{input}}")
    output = _render_template(template, context)
    return {"output": output, "tokens_used": 0}


@node_handler("router")
def handle_router(config: dict, context: dict) -> dict:
    message = _render_template(config.get("message", "{{input}}"), context)
    if not message or message == "{}":
        input_data = context.get("input", {})
        message = input_data.get("question", input_data.get("message", "")) if isinstance(input_data, dict) else str(input_data)

    routes = config.get("routes", [])
    model = config.get("model", "claude-sonnet-4-6")

    if not routes:
        return {"output": {"route": None, "message": message, "reason": "No routes configured"}, "tokens_used": 0}

    routes_description = "\n".join(
        f"- **{r['name']}** (id: {r['id']}): {r.get('description', 'No description')}"
        for r in routes
    )

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model=model,
        max_tokens=256,
        messages=[{"role": "user", "content": f"""You are a routing agent. Based on the user's message, decide which agent should handle it.

Available agents:
{routes_description}

User message: {message}

Respond with ONLY a JSON object: {{"route_id": "<the id of the chosen agent>", "reason": "<brief reason>"}}"""}],
    )

    tokens = response.usage.input_tokens + response.usage.output_tokens
    try:
        raw = response.content[0].text.strip()
        if raw.startswith("```"):
            raw = re.sub(r'^```\w*\n?', '', raw)
            raw = re.sub(r'\n?```$', '', raw)
        decision = json.loads(raw)
    except (json.JSONDecodeError, IndexError):
        decision = {"route_id": routes[0]["id"] if routes else None, "reason": "fallback"}

    return {
        "output": {
            "route": decision.get("route_id"),
            "message": message,
            "reason": decision.get("reason", ""),
        },
        "tokens_used": tokens,
    }


@node_handler("ai_prompt")
def handle_ai_prompt(config: dict, context: dict) -> dict:
    prompt = _render_template(config.get("prompt", ""), context)
    model = config.get("model", "claude-sonnet-4-6")
    max_tokens = config.get("max_tokens", 1024)

    if "claude" in model:
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens
    else:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.choices[0].message.content
        tokens = response.usage.total_tokens

    return {"output": text, "tokens_used": tokens}


@node_handler("ai_classify")
def handle_ai_classify(config: dict, context: dict) -> dict:
    text = _render_template(config.get("text", ""), context)
    categories = config.get("categories", [])

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=100,
        messages=[{"role": "user", "content": f"Classify the following text into one of these categories: {categories}. Only respond with the category name.\n\nText: {text}"}],
    )
    return {"output": response.content[0].text.strip(), "tokens_used": response.usage.input_tokens + response.usage.output_tokens}


@node_handler("ai_extract")
def handle_ai_extract(config: dict, context: dict) -> dict:
    text = _render_template(config.get("text", ""), context)
    fields = config.get("fields", [])

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": f"Extract the following fields from the text and return as JSON: {fields}\n\nText: {text}"}],
    )
    try:
        output = json.loads(response.content[0].text)
    except json.JSONDecodeError:
        output = response.content[0].text

    return {"output": output, "tokens_used": response.usage.input_tokens + response.usage.output_tokens}


@node_handler("ai_summarize")
def handle_ai_summarize(config: dict, context: dict) -> dict:
    text = _render_template(config.get("text", ""), context)
    length = config.get("length", "short")

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[{"role": "user", "content": f"Summarize the following text ({length} summary):\n\n{text}"}],
    )
    return {"output": response.content[0].text, "tokens_used": response.usage.input_tokens + response.usage.output_tokens}


@node_handler("http_request")
def handle_http_request(config: dict, context: dict) -> dict:
    url = _render_template(config.get("url", ""), context)
    method = config.get("method", "GET").upper()
    headers = config.get("headers", {})
    body = config.get("body")

    if body:
        body = _render_template(json.dumps(body), context)

    with httpx.Client(timeout=30) as client:
        response = client.request(method, url, headers=headers, content=body)

    try:
        output = response.json()
    except (json.JSONDecodeError, ValueError):
        output = response.text

    return {"output": {"status_code": response.status_code, "body": output}, "tokens_used": 0}


@node_handler("transform")
def handle_transform(config: dict, context: dict) -> dict:
    operation = config.get("operation", "passthrough")
    data = _resolve_input(config.get("input", ""), context)

    if operation == "passthrough":
        output = data
    elif operation == "json_parse":
        output = json.loads(data) if isinstance(data, str) else data
    elif operation == "template":
        template = config.get("template", "")
        output = _render_template(template, context)
    elif operation == "filter":
        condition = config.get("condition", {})
        if isinstance(data, list):
            key = condition.get("key", "")
            value = condition.get("value", "")
            output = [item for item in data if item.get(key) == value]
        else:
            output = data
    else:
        output = data

    return {"output": output, "tokens_used": 0}


@node_handler("condition")
def handle_condition(config: dict, context: dict) -> dict:
    value = _resolve_input(config.get("input", ""), context)
    operator = config.get("operator", "equals")
    compare_to = config.get("value", "")

    if operator == "equals":
        result = str(value) == str(compare_to)
    elif operator == "contains":
        result = str(compare_to) in str(value)
    elif operator == "greater_than":
        result = float(value) > float(compare_to)
    elif operator == "less_than":
        result = float(value) < float(compare_to)
    elif operator == "is_empty":
        result = not value
    else:
        result = False

    return {"output": {"result": result, "branch": "true" if result else "false"}, "tokens_used": 0}


@node_handler("delay")
def handle_delay(config: dict, context: dict) -> dict:
    import time
    seconds = config.get("seconds", 1)
    time.sleep(min(seconds, 60))
    return {"output": {"waited": seconds}, "tokens_used": 0}


@node_handler("web_search")
def handle_web_search(config: dict, context: dict) -> dict:
    query = _render_template(config.get("query", ""), context)
    if not query or query == "{}":
        input_data = context.get("input", {})
        query = input_data.get("question", input_data.get("message", "")) if isinstance(input_data, dict) else str(input_data)
    max_results = config.get("max_results", 5)

    results = _do_search(query, max_results)
    return {"output": {"query": query, "results": results}, "tokens_used": 0}


def _do_search(query: str, max_results: int = 5) -> list:
    from ddgs import DDGS
    results = []
    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "snippet": r.get("body", ""),
                })
    except Exception:
        pass
    return results


def _render_template(template: str, context: dict) -> str:
    result = template
    input_data = context.get("input", {})
    if isinstance(input_data, dict):
        message = input_data.get("question", input_data.get("message", ""))
        result = result.replace("{{input}}", message if message else json.dumps(input_data))
    else:
        result = result.replace("{{input}}", str(input_data))
    for step_id, step_output in context.get("steps", {}).items():
        result = result.replace(f"{{{{{step_id}}}}}", json.dumps(step_output) if not isinstance(step_output, str) else step_output)
    return result


def _resolve_input(input_ref: str, context: dict):
    if input_ref.startswith("steps."):
        step_id = input_ref.replace("steps.", "")
        return context.get("steps", {}).get(step_id)
    if input_ref == "input":
        return context.get("input", {})
    return input_ref
