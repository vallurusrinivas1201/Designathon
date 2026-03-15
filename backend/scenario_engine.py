"""Financial scenario simulation and predictive modeling (prototype-level)."""
import json
from pathlib import Path
from typing import Dict, Any, List


def load_financial_data(user_id: str) -> Dict[str, Any]:
    """Load user financial data - in production: fetch from encrypted DB."""
    data_path = Path(__file__).parent.parent / "data" / "sample_financial_data.json"
    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if data.get("user_id") != user_id:
        data["user_id"] = user_id
    return data


def calculate_net_worth(data: Dict) -> float:
    """Calculate total net worth from assets minus liabilities."""
    assets = 0
    for acc in data.get("assets", {}).get("bank_accounts", []):
        assets += acc.get("balance", 0)
    for inv in data.get("assets", {}).get("investments", []):
        assets += inv.get("current_value", 0)
    epf = data.get("assets", {}).get("epf", {})
    if epf:
        assets += epf.get("total_balance", 0)
    
    liabilities = 0
    for loan in data.get("liabilities", {}).get("loans", []):
        liabilities += loan.get("outstanding_amount", 0)
    for cc in data.get("liabilities", {}).get("credit_cards", []):
        liabilities += cc.get("outstanding_balance", 0)
    
    return round(assets - liabilities, 2)


def simulate_retirement(data: Dict, params: Dict) -> Dict[str, Any]:
    """Simulate retirement corpus growth."""
    age = data.get("profile", {}).get("age", 30)
    retire_age = params.get("retirement_age", 55)
    monthly_invest = params.get("monthly_investment") or (data.get("cash_flow", {}).get("monthly_income", 0) * 0.2)
    expected_return = params.get("expected_return_pct", 10) / 100
    
    current_corpus = 0
    for inv in data.get("assets", {}).get("investments", []):
        current_corpus += inv.get("current_value", 0)
    epf = data.get("assets", {}).get("epf", {})
    if epf:
        current_corpus += epf.get("total_balance", 0)
    
    years = retire_age - age
    months = years * 12
    # FV = PV(1+r)^n + PMT * [((1+r)^n - 1) / r]
    fv_pv = current_corpus * ((1 + expected_return / 12) ** months)
    fv_pmt = monthly_invest * (((1 + expected_return / 12) ** months - 1) / (expected_return / 12))
    projected_corpus = fv_pv + fv_pmt
    
    return {
        "scenario": "retirement",
        "current_age": age,
        "retirement_age": retire_age,
        "years_to_retirement": years,
        "current_corpus_inr": round(current_corpus, 2),
        "monthly_investment_inr": monthly_invest,
        "expected_return_pct": expected_return * 100,
        "projected_corpus_inr": round(projected_corpus, 2),
        "projected_corpus_cr": round(projected_corpus / 1e7, 2),
    }


def simulate_emi_payoff(data: Dict, params: Dict) -> Dict[str, Any]:
    """Simulate early loan payoff with extra EMI."""
    loan_name = params.get("loan_name") or (data.get("liabilities", {}).get("loans", [{}])[0].get("name", "Loan"))
    loans = [l for l in data.get("liabilities", {}).get("loans", []) if l.get("name") == loan_name]
    if not loans:
        loans = data.get("liabilities", {}).get("loans", [])[:1]
    if not loans:
        return {"error": "No loan found"}
    
    loan = loans[0]
    principal = loan.get("outstanding_amount", 0)
    emi = loan.get("emi", 0)
    rate = loan.get("interest_rate", 0) / 100 / 12
    extra_emi = params.get("extra_emi", 0)
    
    total_emi = emi + extra_emi
    balance = principal
    months = 0
    total_interest = 0
    
    while balance > 0 and months < 360:
        interest = balance * rate
        principal_paid = min(total_emi - interest, balance)
        balance -= principal_paid
        total_interest += interest
        months += 1
    
    original_tenure = loan.get("tenure_months", 36)
    interest_saved = (emi * original_tenure - principal) - total_interest
    
    return {
        "scenario": "emi_payoff",
        "loan_name": loan_name,
        "original_outstanding_inr": principal,
        "original_emi": emi,
        "extra_emi": extra_emi,
        "months_to_payoff": months,
        "total_interest_paid_inr": round(total_interest, 2),
        "interest_saved_inr": round(max(0, interest_saved), 2),
        "months_saved": max(0, original_tenure - months),
    }


def simulate_investment_growth(data: Dict, params: Dict) -> Dict[str, Any]:
    """Project investment portfolio growth."""
    years = params.get("years", 10)
    additional_sip = params.get("additional_sip", 0)
    
    current_value = 0
    for inv in data.get("assets", {}).get("investments", []):
        current_value += inv.get("current_value", 0)
    
    avg_return = 0.12  # 12% assumed
    if data.get("assets", {}).get("investments"):
        returns = [i.get("returns_pct", 10) for i in data["assets"]["investments"] if i.get("returns_pct")]
        if returns:
            avg_return = sum(returns) / len(returns) / 100
    
    monthly_sip = additional_sip
    for inv in data.get("assets", {}).get("investments", []):
        if "SIP" in inv.get("name", ""):
            monthly_sip += (data.get("cash_flow", {}).get("monthly_income", 0) * 0.1)  # Approx
            break
    
    fv = current_value * ((1 + avg_return) ** years)
    fv += monthly_sip * 12 * (((1 + avg_return) ** years - 1) / avg_return) if avg_return else 0
    
    return {
        "scenario": "investment_growth",
        "current_portfolio_inr": round(current_value, 2),
        "years": years,
        "assumed_return_pct": round(avg_return * 100, 2),
        "projected_value_inr": round(fv, 2),
        "projected_value_cr": round(fv / 1e7, 2),
    }


def run_scenario(user_id: str, scenario_type: str, parameters: Dict) -> Dict[str, Any]:
    """Run scenario simulation."""
    data = load_financial_data(user_id)
    
    simulators = {
        "retirement": simulate_retirement,
        "emi_payoff": simulate_emi_payoff,
        "investment_growth": simulate_investment_growth,
    }
    
    if scenario_type not in simulators:
        return {"error": f"Unknown scenario: {scenario_type}", "available": list(simulators.keys())}
    
    return simulators[scenario_type](data, parameters)
