"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";

import { useAuth } from "@/lib/auth";

export default function RegisterPage() {
  const { register } = useAuth();
  const router = useRouter();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    first_name: "",
    phone: "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await register(form);
      router.push("/app");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not register");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel auth-card stack">
      <div>
        <p className="eyebrow">Create account</p>
        <h1>Join the demo</h1>
      </div>
      <form className="stack" onSubmit={onSubmit}>
        {(
          [
            ["username", "Username"],
            ["email", "Email"],
            ["first_name", "First name"],
            ["phone", "Phone (WhatsApp, E.164)"],
            ["password", "Password"],
          ] as const
        ).map(([key, label]) => (
          <label className="field" key={key}>
            <span>{label}</span>
            <input
              type={key === "password" ? "password" : key === "email" ? "email" : "text"}
              value={form[key]}
              onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
              required={key === "username" || key === "email" || key === "password"}
              placeholder={key === "phone" ? "+9198xxxxxxxx" : undefined}
            />
          </label>
        ))}
        {error ? <p className="err-banner">{error}</p> : null}
        <button className="btn primary" disabled={busy} type="submit">
          Create account
        </button>
      </form>
      <p className="hint">
        Already have one? <Link href="/login">Log in</Link>
      </p>
    </div>
  );
}
