# FinanceIQ - AI-Powered Personal Finance Intelligence System

A prototype AI agent that delivers **deeply personalized financial insights** through natural language. It analyzes structured financial data, simulates scenarios, and provides actionable recommendations with user-controlled privacy.

## Features

- **Structured Data Ingestion**: MCP-compatible JSON schema (assets, liabilities, EPF, credit score, investments)
- **AI-Driven Reasoning**: Contextual, personalized responses tied to your numbers
- **Scenario Simulation**: Retirement corpus, EMI payoff, investment growth projections
- **Privacy-Aware**: User toggle to include/exclude financial context per query
- **Secure Auth**: JWT-based authentication with bcrypt

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
# Optional: Create .env with OPENAI_API_KEY for full AI (else rule-based fallback)
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. Login & Chat

- **URL**: http://localhost:5173
- **Demo**: username `demo`, password `demo123`
- Toggle **"Use my financial data for insights"** to control privacy
- Ask: *"How can I improve my retirement corpus?"*, *"Should I pay off my car loan early?"*

## Project Structure

```
Designathon/
├── data/
│   ├── financial_schema.json   # MCP-compatible schema
│   └── sample_financial_data.json
├── backend/
│   ├── main.py                 # FastAPI app
│   ├── auth.py                 # JWT auth
│   ├── ai_engine.py            # AI reasoning
│   ├── scenario_engine.py      # Simulations
│   └── models.py               # Pydantic models
├── frontend/
│   └── src/
│       ├── App.jsx             # Chat UI
│       └── api.js              # API client
└── README.md
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/login` | POST | Login (returns JWT) |
| `/chat` | POST | Natural language Q&A |
| `/scenario` | POST | Run simulation |
| `/data/ingest` | POST | Ingest financial data |
| `/data/summary` | GET | Net worth summary |
| `/schema` | GET | Financial schema |

## Performance Indicators

- **Response relevance**: Contextual (ties to user data)
- **Personalization**: High (references EPF, loans, goals)
- **Latency**: Target <2s
- **Privacy**: User-controlled data sharing per query

## Deployment (share with others)

- **Frontend**: Deploy to **Netlify** (drag-and-drop the `frontend/dist` folder or connect Git).
- **Backend**: Deploy to **Render** (free tier); Netlify doesn’t run Python backends.
- In Netlify, set env var **VITE_API_URL** to your Render backend URL.

See **[DEPLOY.md](DEPLOY.md)** for step-by-step Netlify + Render instructions.

## Differentiation from Generic Budgeting Tools

1. **Reasoning**: Explains *why* based on your specific numbers
2. **Strategy optimization**: Tactical moves (e.g., refinance suggestion from CIBIL score)
3. **Scenario modeling**: Project retirement corpus, interest saved on early payoff
4. **Goal linkage**: Connects recommendations to stated goals
