const API_BASE = import.meta.env.VITE_API_URL || '/api';

function getToken() {
  return localStorage.getItem('token');
}

function getHeaders(includeAuth = true) {
  const headers = { 'Content-Type': 'application/json' };
  const token = getToken();
  if (includeAuth && token) headers['Authorization'] = `Bearer ${token}`;
  return headers;
}

export async function login(username, password) {
  try {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: getHeaders(false),
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Login failed');
    }
    return res.json();
  } catch (err) {
    if (err.message === 'Failed to fetch' || err.name === 'TypeError') {
      throw new Error('Cannot reach server. Is the backend running? (cd backend && python -m uvicorn main:app --port 8000)');
    }
    throw err;
  }
}

export async function chat(message, includeFinancialContext = true) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ message, include_financial_context: includeFinancialContext }),
  });
  if (!res.ok) throw new Error('Chat request failed');
  return res.json();
}

export async function runScenario(scenarioType, parameters = {}) {
  const res = await fetch(`${API_BASE}/scenario`, {
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify({ scenario_type: scenarioType, parameters }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Scenario failed');
  }
  return res.json();
}

export async function getSummary() {
  const res = await fetch(`${API_BASE}/data/summary`, { headers: getHeaders() });
  if (!res.ok) throw new Error('Failed to fetch summary');
  return res.json();
}
