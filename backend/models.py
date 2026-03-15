"""Pydantic models for financial data and API."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# --- Financial Data Models (MCP-compatible) ---
class BankAccount(BaseModel):
    name: str
    balance: float
    currency: str = "INR"
    account_type: str = "savings"


class Investment(BaseModel):
    name: str
    type: str  # mutual_fund, stocks, bonds, fd, gold
    current_value: float
    invested_amount: float
    returns_pct: Optional[float] = None


class EPF(BaseModel):
    employee_contribution: float
    employer_contribution: float
    total_balance: float
    interest_rate: float = 8.25


class Loan(BaseModel):
    name: str
    outstanding_amount: float
    emi: float
    interest_rate: float
    tenure_months: int


class CreditCard(BaseModel):
    name: str
    outstanding_balance: float
    credit_limit: float
    minimum_due: float


class FinancialProfile(BaseModel):
    age: Optional[int] = None
    income_monthly: Optional[float] = None
    occupation: Optional[str] = None
    financial_goals: List[str] = []


class Assets(BaseModel):
    bank_accounts: List[BankAccount] = []
    investments: List[Investment] = []
    epf: Optional[EPF] = None
    real_estate: List[dict] = []


class Liabilities(BaseModel):
    loans: List[Loan] = []
    credit_cards: List[CreditCard] = []


class CreditScore(BaseModel):
    score: int
    provider: str = "CIBIL"
    last_checked: Optional[str] = None


class CashFlow(BaseModel):
    monthly_income: float
    monthly_expenses: float
    savings_rate: Optional[float] = None


class FinancialData(BaseModel):
    """Complete financial profile - MCP-compatible structure."""
    user_id: str
    last_updated: str
    profile: FinancialProfile
    assets: Assets
    liabilities: Liabilities
    credit_score: Optional[CreditScore] = None
    cash_flow: Optional[CashFlow] = None


# --- Auth Models ---
class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = None


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


# --- Chat Models ---
class ChatMessage(BaseModel):
    role: str  # user | assistant | system
    content: str


class ChatRequest(BaseModel):
    message: str
    include_financial_context: bool = True  # User controls data sharing


# --- Scenario Simulation ---
class ScenarioRequest(BaseModel):
    scenario_type: str  # retirement | emi_payoff | savings_goal | investment_growth
    parameters: dict = Field(default_factory=dict)
