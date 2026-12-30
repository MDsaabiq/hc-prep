import { useCallback, useEffect, useState } from "react";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const TOKEN_KEY = "orders_auth_token";
const USER_KEY = "orders_auth_user";

function parseApiError(data, fallback) {
  if (!data) return fallback;
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail) && data.detail.length > 0) {
    return data.detail
      .map((err) => {
        const field = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : "";
        return field ? `${field}: ${err.msg}` : err.msg;
      })
      .join(" · ");
  }
  return fallback;
}

function formatAmount(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

function formatTimestamp(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem(TOKEN_KEY) || "");
  const [username, setUsername] = useState(() => localStorage.getItem(USER_KEY) || "");

  // Login form state
  const [loginUser, setLoginUser] = useState("");
  const [loginPass, setLoginPass] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);

  // Orders state
  const [orders, setOrders] = useState([]);
  const [loadingOrders, setLoadingOrders] = useState(false);
  const [hasLoaded, setHasLoaded] = useState(false);

  // Add order form state
  const [item, setItem] = useState("");
  const [amount, setAmount] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Error states
  const [networkError, setNetworkError] = useState("");
  const [formError, setFormError] = useState("");
  const [loginError, setLoginError] = useState("");

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    setToken("");
    setUsername("");
    setOrders([]);
    setHasLoaded(false);
    setFormError("");
    setNetworkError("");
  }, []);

  const fetchOrders = useCallback(
    async (activeToken) => {
      if (!activeToken) return;
      setLoadingOrders(true);
      setNetworkError("");
      try {
        const res = await fetch(`${API_BASE}/orders`, {
          headers: { Authorization: `Bearer ${activeToken}` },
        });
        const data = await res.json().catch(() => null);
        if (res.status === 401) {
          clearSession();
          setLoginError("Your session expired. Please sign in again.");
          return;
        }
        if (!res.ok) {
          setNetworkError(parseApiError(data, `Server error (${res.status})`));
          return;
        }
        setOrders(Array.isArray(data) ? data : []);
        setHasLoaded(true);
      } catch {
        setNetworkError(
          `Network error: could not reach ${API_BASE}. Make sure the FastAPI server is running.`
        );
      } finally {
        setLoadingOrders(false);
      }
    },
    [clearSession]
  );

  useEffect(() => {
    if (token) {
      fetchOrders(token);
    }
  }, [token, fetchOrders]);

  async function handleLogin(e) {
    e.preventDefault();
    setLoginError("");
    setNetworkError("");

    const trimmedUser = loginUser.trim();
    if (!trimmedUser || !loginPass) {
      setLoginError("Enter both username and password.");
      return;
    }

    setLoginLoading(true);
    try {
      const res = await fetch(`${API_BASE}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: trimmedUser, password: loginPass }),
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        setLoginError(parseApiError(data, `Login failed (${res.status})`));
        return;
      }
      localStorage.setItem(TOKEN_KEY, data.token);
      localStorage.setItem(USER_KEY, data.username);
      setToken(data.token);
      setUsername(data.username);
      setLoginPass("");
    } catch {
      setNetworkError(
        `Network error: could not reach ${API_BASE}. Make sure the FastAPI server is running.`
      );
    } finally {
      setLoginLoading(false);
    }
  }

  async function handleAddOrder(e) {
    e.preventDefault();
    setFormError("");
    setNetworkError("");

    const trimmedItem = item.trim();
    if (!trimmedItem) {
      setFormError("Please enter an item name.");
      return;
    }
    if (amount === "" || Number.isNaN(Number(amount))) {
      setFormError("Please enter a valid numeric amount.");
      return;
    }

    setSubmitting(true);
    try {
      const res = await fetch(`${API_BASE}/orders`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          item: trimmedItem,
          amount: Number(amount),
        }),
      });
      const data = await res.json().catch(() => null);
      if (res.status === 401) {
        clearSession();
        setLoginError("Your session expired. Please sign in again.");
        return;
      }
      if (!res.ok) {
        setFormError(parseApiError(data, `Could not add order (${res.status})`));
        return;
      }
      setOrders((prev) => [...prev, data]);
      setHasLoaded(true);
      setItem("");
      setAmount("");
    } catch {
      setNetworkError(
        `Network error: could not reach ${API_BASE}. Your order was not saved.`
      );
    } finally {
      setSubmitting(false);
    }
  }

  function fillTestUser(user, pass) {
    setLoginUser(user);
    setLoginPass(pass);
    setLoginError("");
  }

  const totalAmount = orders.reduce((sum, o) => sum + Number(o.amount || 0), 0);

  return (
    <div className="page">
      <div className="container">
        <header className="header">
          <div>
            <p className="eyebrow">Order Manager</p>
            <h1>Orders</h1>
          </div>
          {token && (
            <div className="user-bar">
              <span className="user-badge">
                <span className="dot" />
                {username}
              </span>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => fetchOrders(token)}
                disabled={loadingOrders}
              >
                {loadingOrders ? "Refreshing…" : "Refresh"}
              </button>
              <button
                type="button"
                className="btn btn-ghost"
                onClick={clearSession}
              >
                Sign out
              </button>
            </div>
          )}
        </header>

        {networkError && (
          <div className="alert alert-error" role="alert">
            <div className="alert-body">
              <strong>Connection error</strong>
              <p>{networkError}</p>
            </div>
            {token && (
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => fetchOrders(token)}
                disabled={loadingOrders}
              >
                Retry
              </button>
            )}
          </div>
        )}

        {!token ? (
          <section className="card login-card">
            <h2>Sign in</h2>
            <p className="muted">
              Sign in with one of the test accounts to view and manage your own orders.
            </p>

            <form onSubmit={handleLogin} className="stack" noValidate>
              <label className="field">
                <span>Username</span>
                <input
                  type="text"
                  value={loginUser}
                  onChange={(e) => setLoginUser(e.target.value)}
                  placeholder="alice"
                  autoComplete="username"
                />
              </label>

              <label className="field">
                <span>Password</span>
                <input
                  type="password"
                  value={loginPass}
                  onChange={(e) => setLoginPass(e.target.value)}
                  placeholder="••••••••"
                  autoComplete="current-password"
                />
              </label>

              {loginError && (
                <p className="inline-error" role="alert">
                  {loginError}
                </p>
              )}

              <button
                type="submit"
                className="btn btn-primary"
                disabled={loginLoading}
              >
                {loginLoading ? "Signing in…" : "Sign in"}
              </button>
            </form>

            <div className="test-users">
              <span className="test-users-label">Test users:</span>
              <button
                type="button"
                className="pill"
                onClick={() => fillTestUser("alice", "alice123")}
              >
                alice / alice123
              </button>
              <button
                type="button"
                className="pill"
                onClick={() => fillTestUser("bob", "bob123")}
              >
                bob / bob123
              </button>
            </div>
          </section>
        ) : (
          <main className="stack-lg">
            <section className="card">
              <h2>Add order</h2>
              <form onSubmit={handleAddOrder} className="order-form" noValidate>
                <label className="field field-grow">
                  <span>Item</span>
                  <input
                    type="text"
                    value={item}
                    onChange={(e) => setItem(e.target.value)}
                    placeholder="e.g. Mechanical keyboard"
                    maxLength={120}
                  />
                </label>

                <label className="field field-amount">
                  <span>Amount (USD)</span>
                  <input
                    type="number"
                    step="0.01"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    placeholder="0.00"
                  />
                </label>

                <button
                  type="submit"
                  className="btn btn-primary order-submit"
                  disabled={submitting}
                >
                  {submitting ? "Adding…" : "Add order"}
                </button>
              </form>

              {formError && (
                <p className="inline-error" role="alert">
                  {formError}
                </p>
              )}
            </section>

            <section className="card">
              <div className="list-header">
                <div>
                  <h2>Your orders</h2>
                  <p className="muted">
                    Showing only orders owned by <strong>{username}</strong>.
                  </p>
                </div>
                {orders.length > 0 && (
                  <div className="summary">
                    <span className="summary-count">
                      {orders.length} {orders.length === 1 ? "order" : "orders"}
                    </span>
                    <span className="summary-total">
                      {formatAmount(totalAmount)}
                    </span>
                  </div>
                )}
              </div>

              {loadingOrders && !hasLoaded ? (
                <div className="empty-state">
                  <p className="muted">Loading orders…</p>
                </div>
              ) : orders.length === 0 ? (
                <div className="empty-state" data-testid="empty-orders">
                  <p className="empty-title">No orders yet</p>
                  <p className="muted">
                    {networkError
                      ? "Orders could not be loaded while offline. Try retrying once the backend is back up."
                      : "Add your first order using the form above."}
                  </p>
                </div>
              ) : (
                <ul className="order-list">
                  {orders.map((order) => (
                    <li key={order.id} className="order-row">
                      <div className="order-main">
                        <span className="order-id">#{order.id}</span>
                        <div>
                          <div className="order-item">{order.item}</div>
                          <div className="order-meta">
                            {formatTimestamp(order.created_at)}
                          </div>
                        </div>
                      </div>
                      <div className="order-amount">
                        {formatAmount(order.amount)}
                      </div>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </main>
        )}
      </div>
    </div>
  );
}
