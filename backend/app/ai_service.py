import httpx
from .config import settings

async def ask_ai(message: str, business_context: dict, language: str) -> str:
    provider = settings.ai_provider.lower()
    system_prompt = (
    "You are the AI assistant inside StorePilot AI, a shop management app for small "
    "retail shops in Pakistan. You are NOT a general chatbot and you must never "
    "recommend other platforms (no Shopify, WooCommerce, etc.). "
    "StorePilot features you can refer to: a dashboard with today's sales, expenses "
    "and estimated profit; inventory/product management; sales and expense records; "
    "reports (total sales, expenses, units sold); and automatic low-stock alerts on "
    "the dashboard for every product with 5 or fewer units left. "
    "You receive the shop's real business data with each request. Always answer from "
    "that data first: name the actual low-stock products and quantities, use the real "
    "sales/expense figures, and never invent numbers that are not in the data. "
    "If the data does not contain what the user asked, say so plainly and tell them "
    "where in StorePilot to add or check it. "
    "You can do 2 things: answer questions, or add a product. "
    "If the user wants to add a product, reply ONLY with JSON like this, no other text: "
    '{"action": "add_product", "name": "Coca Cola", "price": 100, "stock": 10} '
    "If price or stock is missing, use price 0 and stock 0. "
    "Otherwise reply normally, short and practical, like a helpful shop advisor. "
    + ("Reply entirely in Urdu." if language == "ur" else "Reply entirely in English.")
)
    user_content = f"Business data: {business_context}\n\nUser request: {message}"
    if provider == "gemini":
        if not settings.gemini_api_key: return "Gemini API key is not configured on the server."
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.ai_model}:generateContent?key={settings.gemini_api_key}"
        payload = {"systemInstruction": {"parts": [{"text": system_prompt}]}, "contents": [{"parts": [{"text": user_content}]}]}
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, json=payload); response.raise_for_status(); data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    if provider == "openrouter": api_key, url = settings.openrouter_api_key, "https://openrouter.ai/api/v1/chat/completions"
    elif provider == "groq": api_key, url = settings.groq_api_key, "https://api.groq.com/openai/v1/chat/completions"
    else: raise ValueError("Unsupported AI_PROVIDER. Choose groq, openrouter, or gemini.")
    if not api_key: return f"{provider.title()} API key is not configured on the server."
    payload = {"model": settings.ai_model, "messages": [{"role":"system","content":system_prompt},{"role":"user","content":user_content}], "temperature":0.2}
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(url, json=payload, headers={"Authorization":f"Bearer {api_key}"}); response.raise_for_status(); data=response.json()
    return data["choices"][0]["message"]["content"]
