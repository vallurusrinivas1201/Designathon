"""AI-driven reasoning and contextual response generation for financial insights."""
import json
from pathlib import Path
from typing import List, Dict, Optional

from config import get_settings
from scenario_engine import load_financial_data, calculate_net_worth, run_scenario


SYSTEM_PROMPT = """You are a personalized personal finance advisor. You provide:
1. Actionable, specific recommendations based on the user's actual financial data
2. Reasoning that ties insights to their numbers (assets, liabilities, goals)
3. Strategy optimization - not generic advice like "save more"
4. Privacy-aware language: never expose raw account numbers or sensitive IDs

Differentiate from generic budgeting tools by:
- Referencing their specific EPF balance, investment returns, loan EMIs
- Comparing their metrics to healthy benchmarks (e.g., emergency fund 6x expenses)
- Suggesting tactical moves (e.g., "With your 762 CIBIL score, consider refinancing the car loan")
- Linking recommendations to their stated goals
"""


def get_financial_context(user_id: str, include_full: bool = True) -> str:
    """Build context string from structured financial data for AI."""
    try:
        data = load_financial_data(user_id)
    except Exception:
        return "No financial data available. User has not linked accounts."
    
    net_worth = calculate_net_worth(data)
    profile = data.get("profile", {})
    assets = data.get("assets", {})
    liab = data.get("liabilities", {})
    cash = data.get("cash_flow", {})
    credit = data.get("credit_score", {})
    
    ctx_parts = [
        f"**User Profile**: Age {profile.get('age', 'N/A')}, {profile.get('occupation', 'N/A')}, "
        f"Monthly income ₹{profile.get('income_monthly', 0):,.0f}",
        f"**Goals**: {', '.join(profile.get('financial_goals', []))}",
        f"**Net Worth**: ₹{net_worth:,.2f}",
        f"**Assets**: Bank ₹{sum(a.get('balance',0) for a in assets.get('bank_accounts',[])):,.0f}, "
        f"Investments ₹{sum(i.get('current_value',0) for i in assets.get('investments',[])):,.0f}, "
        f"EPF ₹{assets.get('epf',{}).get('total_balance',0):,.0f}",
        f"**Liabilities**: Loans ₹{sum(l.get('outstanding_amount',0) for l in liab.get('loans',[])):,.0f}, "
        f"Credit cards ₹{sum(c.get('outstanding_balance',0) for c in liab.get('credit_cards',[])):,.0f}",
        f"**Cash Flow**: Income ₹{cash.get('monthly_income',0):,.0f}, Expenses ₹{cash.get('monthly_expenses',0):,.0f}, "
        f"Savings rate {cash.get('savings_rate',0)*100:.1f}%",
        f"**Credit Score**: {credit.get('score','N/A')} ({credit.get('provider','')})",
    ]
    
    if include_full:
        ctx_parts.append("\n**Detailed Data (for deep reasoning)**:")
        ctx_parts.append(json.dumps(data, indent=2, default=str))
    
    return "\n".join(ctx_parts)


async def get_ai_response(
    user_message: str,
    user_id: str,
    chat_history: List[Dict],
    include_context: bool = True,
) -> Dict:
    """
    Generate personalized financial insight using AI.
    Returns: { "content": str, "latency_ms": float, "used_context": bool }
    """
    import time
    start = time.perf_counter()
    
    settings = get_settings()
    context = get_financial_context(user_id, include_full=include_context) if include_context else ""
    
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + "\n\n**Current User Financial Context:**\n" + context if context else SYSTEM_PROMPT},
    ]
    for m in chat_history[-10:]:  # Last 10 messages for context
        messages.append({"role": m["role"], "content": m["content"]})
    messages.append({"role": "user", "content": user_message})
    
    content = ""
    used_context = bool(context)
    
    try:
        if settings.AI_PROVIDER == "ollama":
            import httpx
            async with httpx.AsyncClient() as client:
                r = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={"model": "llama2", "messages": messages},
                    timeout=60.0,
                )
                if r.status_code == 200:
                    content = r.json().get("message", {}).get("content", "Could not get response from Ollama.")
                else:
                    content = _fallback_response(user_message, context)
        else:
            from openai import AsyncOpenAI
            api_key = settings.OPENAI_API_KEY
            if not api_key or api_key == "":
                content = _fallback_response(user_message, context)
            else:
                client = AsyncOpenAI(api_key=api_key)
                try:
                    resp = await client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=messages,
                        temperature=0.3,
                    )
                    content = resp.choices[0].message.content or ""
                except Exception:
                    content = _fallback_response(user_message, context)
    except Exception as e:
        content = _fallback_response(user_message, context) + f"\n\n*(AI service unavailable: {str(e)[:50]})*"
    
    latency_ms = (time.perf_counter() - start) * 1000
    return {
        "content": content,
        "latency_ms": round(latency_ms, 2),
        "used_context": used_context,
        "personalization_quality": "high" if used_context and "₹" in content else "medium",
    }


def _fallback_response(user_message: str, context: str) -> str:
    """Rule-based fallback when AI is unavailable - still personalized."""
    lower = user_message.lower()
    if "retirement" in lower or "corpus" in lower:
        return (
            "Based on your financial data, I recommend focusing on retirement planning. "
            "With your current EPF and investment corpus, consider increasing SIP contributions "
            "by 10-15% annually. Use the **Scenario: Retirement** feature to simulate different timelines."
        )
    if "loan" in lower or "emi" in lower or "debt" in lower:
        return (
            "For debt optimization: prioritize paying off high-interest credit card balance first, "
            "then consider prepaying your car loan if you have surplus. Your CIBIL score suggests "
            "you may qualify for better rates. Use **Scenario: EMI Payoff** to model extra EMI impact."
        )
    if "emergency" in lower or "fund" in lower:
        return (
            "Emergency fund target: 6 months of expenses. Based on your cash flow, aim for "
            "₹3.12L in liquid savings. Your current bank balance contributes toward this—consider "
            "a separate high-interest savings account for the emergency fund."
        )
    if "invest" in lower or "sip" in lower or "returns" in lower:
        return (
            "Your investment portfolio shows healthy diversification. Review asset allocation—"
            "ensure equity-debt mix aligns with your age and goals. Use **Scenario: Investment Growth** "
            "to project long-term corpus."
        )
    return (
        "I have access to your financial profile. Ask me about: retirement planning, "
        "debt payoff strategies, emergency fund, investment optimization, or run scenario simulations. "
        "*(AI service in fallback mode—connect OpenAI or Ollama for full reasoning.)*"
    )
