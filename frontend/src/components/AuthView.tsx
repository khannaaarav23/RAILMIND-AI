import { type FormEvent, useState } from "react";

import { login, signup } from "../api/client";
import type { UserResponse } from "../types/api";

interface AuthViewProps {
  onSignedIn: (user: UserResponse) => void;
  theme: "light" | "dark";
  onToggleTheme: () => void;
}

export function AuthView({ onSignedIn, theme, onToggleTheme }: AuthViewProps) {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [displayName, setDisplayName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      if (mode === "signup") {
        await signup({ display_name: displayName, email, password });
      }
      const result = await login(email, password);
      onSignedIn(result.user);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Could not sign in.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-visual">
        <div className="auth-visual-brand">
          <span className="auth-visual-mark" role="img" aria-label="RAILMIND AI rail and signal mark">
            <svg viewBox="0 0 64 64" aria-hidden="true">
              <defs>
                <linearGradient id="railmind-mark-gradient" x1="8" y1="8" x2="58" y2="58" gradientUnits="userSpaceOnUse">
                  <stop stopColor="#19a99a" />
                  <stop offset="1" stopColor="#105e6a" />
                </linearGradient>
              </defs>
              <rect x="1" y="1" width="62" height="62" rx="19" fill="url(#railmind-mark-gradient)" />
              <path d="M17 51 26 40M47 51 38 40" fill="none" stroke="#baf4e8" strokeLinecap="round" strokeWidth="2.6" />
              <path d="M24 44h16M27 40h10" fill="none" stroke="#baf4e8" strokeLinecap="round" strokeWidth="2" />
              <path d="M22 33V23a6 6 0 0 1 6-6h9a6 6 0 0 1 6 6v10l4 6H18l4-6Z" fill="#f1fffc" />
              <path d="M26 22h6v7h-6zM35 22h4v7h-4z" fill="#126c70" />
              <path d="M25 33h14" stroke="#126c70" strokeLinecap="round" strokeWidth="2.4" />
              <circle cx="25" cy="35.5" r="1.7" fill="#f4bd65" />
              <circle cx="39" cy="35.5" r="1.7" fill="#f4bd65" />
              <circle cx="47" cy="17" r="4.3" fill="#ffd98f" stroke="#fff5d7" strokeWidth="1.4" />
            </svg>
          </span>
          <div><h1>RAILMIND <span>AI</span></h1><p>YOUR PERSONAL RAILWAY SANDBOX</p></div>
        </div>
        <div className="auth-photo" aria-hidden="true" />
      </div>
      <section className="auth-card" aria-labelledby="auth-title">
        <div className="auth-theme-row"><button type="button" className="btn-secondary theme-toggle" onClick={onToggleTheme} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`} aria-pressed={theme === "dark"}><span aria-hidden="true">{theme === "dark" ? "☀" : "◐"}</span>{theme === "dark" ? "Light mode" : "Dark mode"}</button></div>
        <h1 id="auth-title">{mode === "login" ? "Welcome back" : "Create your account"}</h1>
        <p className="auth-copy">
          Sign in to explore the public timetable and the simulation tools available to your role.
        </p>

        <div className="auth-switch" role="tablist" aria-label="Account access">
          <button
            type="button"
            role="tab"
            aria-selected={mode === "login"}
            className={mode === "login" ? "selected" : ""}
            onClick={() => { setMode("login"); setError(null); }}
          >
            Sign in
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === "signup"}
            className={mode === "signup" ? "selected" : ""}
            onClick={() => { setMode("signup"); setError(null); }}
          >
            Sign up
          </button>
        </div>

        <form className="auth-form" onSubmit={(event) => void submit(event)}>
          {mode === "signup" ? (
            <label>
              Your name
              <input
                autoComplete="name"
                maxLength={80}
                required
                value={displayName}
                onChange={(event) => setDisplayName(event.target.value)}
              />
            </label>
          ) : null}
          <label>
            Email
            <input
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </label>
          <label>
            Password {mode === "signup" ? <span className="muted-note">(12+ characters)</span> : null}
            <input
              type="password"
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              minLength={mode === "signup" ? 12 : 1}
              maxLength={128}
              required
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          {error ? <p className="auth-error" role="alert">{error}</p> : null}
          <button className="btn-primary auth-submit" type="submit" disabled={busy}>
            {busy ? "One moment…" : mode === "login" ? "Sign in" : "Create viewer account"}
          </button>
        </form>

        <p className="auth-footnote">
          New accounts start as viewers. An admin can promote trusted accounts to admin.
          Schedules are static snapshots; there is no live train tracking.
        </p>
      </section>
    </main>
  );
}
