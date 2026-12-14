"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";

import { useAuth } from "@/lib/auth";

export default function LoginPage() {
  const { login, user, loading } = useAuth();
  const router = useRouter();
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin1234");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!loading && user) {
      router.replace(user.is_admin ? "/admin/notifications" : "/app");
    }
  }, [loading, user, router]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await login(username, password);
      router.push("/app");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel auth-card stack">
      <div>
        <p className="eyebrow">Sign in</p>
        <h1>Welcome back</h1>
        <p className="muted">Login fires the Login trigger on all enabled channels.</p>
      </div>
      <form className="stack" onSubmit={onSubmit}>
        <label className="field">
          <span>Username</span>
          <input value={username} onChange={(e) => setUsername(e.target.value)} required />
        </label>
        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>
        {error ? <p className="err-banner">{error}</p> : null}
        <button className="btn primary" type="submit" disabled={busy}>
          {busy ? "Signing in…" : "Log in"}
        </button>
      </form>
      <p className="hint">
        Demo admin: <code>admin / admin1234</code> · user: <code>demo / demo1234</code>
      </p>
      <p className="hint">
        <Link href="/register">Create an account</Link> ·{" "}
        <Link href="/forgot-password">Forgot password</Link>
      </p>
    </div>
  );
}
