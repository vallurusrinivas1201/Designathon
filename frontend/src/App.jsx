import React, { useState, useEffect } from 'react';
import { chat, runScenario, login, getSummary } from './api';
import './App.css';

function LoginScreen({ onLogin }) {
  const [username, setUsername] = useState('demo');
  const [password, setPassword] = useState('demo123');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const data = await login(username, password);
      localStorage.setItem('token', data.access_token);
      onLogin();
    } catch (err) {
      setError(err.message || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-screen">
      <div className="login-card">
        <div className="brand">
          <span className="logo">₹</span>
          <h1>FinanceIQ</h1>
          <p>AI-Powered Personal Finance Intelligence</p>
        </div>
        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
          />
          {error && <div className="error">{error}</div>}
          <button type="submit" disabled={loading}>
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
        <p className="hint">Demo: demo / demo123</p>
      </div>
    </div>
  );
}

function ChatMessageBubble({ msg }) {
  const isUser = msg.role === 'user';
  return (
    <div className={`bubble ${isUser ? 'user' : 'assistant'}`}>
      {!isUser && <span className="avatar">AI</span>}
      <div className="content">
        {msg.content}
        {msg.latency_ms != null && (
          <span className="meta"> · {msg.latency_ms}ms</span>
        )}
      </div>
    </div>
  );
}

function ScenarioCard({ scenario, onAsk }) {
  const labels = {
    retirement: 'Retirement Corpus',
    emi_payoff: 'Loan Payoff',
    investment_growth: 'Investment Growth',
  };
  return (
    <button
      className="scenario-card"
      onClick={() => onAsk(`Run ${scenario} scenario`)}
    >
      {labels[scenario] || scenario}
    </button>
  );
}

function App() {
  const [authenticated, setAuthenticated] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [includeContext, setIncludeContext] = useState(true);
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    setAuthenticated(!!token);
    if (token) getSummary().then(setSummary).catch(() => {});
  }, [authenticated]);

  const handleLogout = () => {
    localStorage.removeItem('token');
    setAuthenticated(false);
    setMessages([]);
  };

  const sendMessage = async (text) => {
    if (!text.trim() || loading) return;
    const userMsg = { role: 'user', content: text.trim() };
    setMessages((m) => [...m, userMsg]);
    setInput('');
    setLoading(true);

    try {
      // Check for scenario requests
      const lower = text.toLowerCase();
      if (lower.includes('retirement') && (lower.includes('scenario') || lower.includes('simulate'))) {
        const res = await runScenario('retirement', {});
        const content = `**Retirement Scenario:**\n\nProjected corpus at 55: ₹${(res.projected_corpus_inr / 1e5).toFixed(2)} Lakh\nCurrent corpus: ₹${(res.current_corpus_inr / 1e5).toFixed(2)} Lakh\nMonthly investment: ₹${res.monthly_investment_inr.toLocaleString()}\nYears to retirement: ${res.years_to_retirement}`;
        setMessages((m) => [...m, { role: 'assistant', content }]);
      } else if (lower.includes('emi') && (lower.includes('payoff') || lower.includes('scenario'))) {
        const res = await runScenario('emi_payoff', { extra_emi: 2000 });
        const content = `**EMI Payoff Scenario:**\n\nLoan: ${res.loan_name}\nMonths to payoff: ${res.months_to_payoff}\nInterest saved: ₹${res.interest_saved_inr?.toLocaleString() || 0}\nMonths saved: ${res.months_saved || 0}`;
        setMessages((m) => [...m, { role: 'assistant', content }]);
      } else {
        const res = await chat(text, includeContext);
        setMessages((m) => [...m, { role: 'assistant', content: res.response, latency_ms: res.latency_ms }]);
      }
    } catch (err) {
      setMessages((m) => [...m, { role: 'assistant', content: `Error: ${err.message}` }]);
    } finally {
      setLoading(false);
    }
  };

  const suggestions = [
    'How can I improve my retirement corpus?',
    'Should I pay off my car loan early?',
    'Is my emergency fund sufficient?',
    'Optimize my investment allocation',
  ];

  if (!authenticated) {
    return <LoginScreen onLogin={() => setAuthenticated(true)} />;
  }

  return (
    <div className="app">
      <header className="header">
        <div className="brand-small">
          <span className="logo">₹</span>
          <h1>FinanceIQ</h1>
        </div>
        <div className="header-actions">
          <label className="privacy-toggle">
            <input
              type="checkbox"
              checked={includeContext}
              onChange={(e) => setIncludeContext(e.target.checked)}
            />
            <span>Use my financial data for insights</span>
          </label>
          {summary && (
            <span className="net-worth">Net Worth: ₹{(summary.net_worth_inr / 1e5).toFixed(2)}L</span>
          )}
          <button className="logout" onClick={handleLogout}>Logout</button>
        </div>
      </header>

      <main className="main">
        <aside className="sidebar">
          <h3>Quick Scenarios</h3>
          <ScenarioCard scenario="retirement" onAsk={sendMessage} />
          <ScenarioCard scenario="emi_payoff" onAsk={sendMessage} />
          <ScenarioCard scenario="investment_growth" onAsk={sendMessage} />
        </aside>

        <div className="chat-area">
          {messages.length === 0 ? (
            <div className="welcome">
              <h2>Ask me anything about your finances</h2>
              <p>I have access to your assets, liabilities, EPF, credit score, and goals.</p>
              <div className="suggestions">
                {suggestions.map((s) => (
                  <button key={s} onClick={() => sendMessage(s)} className="suggestion">
                    {s}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="messages">
              {messages.map((msg, i) => (
                <ChatMessageBubble key={i} msg={msg} />
              ))}
              {loading && (
                <div className="bubble assistant">
                  <span className="avatar">AI</span>
                  <div className="content typing">Thinking...</div>
                </div>
              )}
            </div>
          )}

          <form
            className="input-area"
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input);
            }}
          >
            <input
              type="text"
              placeholder="Ask about retirement, debt, investments..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
            />
            <button type="submit" disabled={loading || !input.trim()}>Send</button>
          </form>
        </div>
      </main>
    </div>
  );
}

export default App;
