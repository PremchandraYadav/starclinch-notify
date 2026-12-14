"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";

import { api } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    setMsg("");
    try {
      const res = await api.passwordReset(email);
      setMsg(res.detail);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Request failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel auth-card stack">
      <div>
        <p className="eyebrow">Password reset</p>
        <h1>Request a reset</h1>
        <p className="muted">
          This fires the <code>password_reset</code> trigger (enable its templates in admin
          first).
        </p>
      </div>
      <form className="stack" onSubmit={onSubmit}>
        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>
        {msg ? <p className="ok-banner">{msg}</p> : null}
        {error ? <p className="err-banner">{error}</p> : null}
        <button className="btn primary" disabled={busy} type="submit">
          Send reset notification
        </button>
      </form>
      <p className="hint">
        <Link href="/login">Back to login</Link>
      </p>
    </div>
  );
}
