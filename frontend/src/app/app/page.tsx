"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useEffect, useState } from "react";

import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { isOneSignalConfigured, requestWebPush } from "@/lib/onesignal";

export default function DashboardPage() {
  const { user, loading, refreshUser } = useAuth();
  const router = useRouter();
  const [phone, setPhone] = useState("");
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!loading && !user) router.replace("/login");
  }, [loading, user, router]);

  useEffect(() => {
    if (user?.profile?.phone) setPhone(user.profile.phone);
  }, [user]);

  if (loading || !user) {
    return <p className="muted">Loading…</p>;
  }

  async function savePhone(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api.updateMe({ phone });
      await refreshUser();
      setMsg("Phone saved for WhatsApp tests.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Save failed");
    } finally {
      setBusy(false);
    }
  }

  async function enablePush() {
    setBusy(true);
    setError("");
    setMsg("");
    try {
      if (!isOneSignalConfigured()) {
        setMsg(
          "OneSignal app id not set (NEXT_PUBLIC_ONESIGNAL_APP_ID). Backend still dry-runs web push."
        );
        return;
      }
      const playerId = await requestWebPush();
      if (!playerId) {
        setError("Could not get a player id — allow notifications in the browser.");
        return;
      }
      await api.pushSubscribe(playerId);
      await refreshUser();
      setMsg(`Web push subscribed (${playerId.slice(0, 8)}…)`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Subscribe failed");
    } finally {
      setBusy(false);
    }
  }

  async function fireInactive() {
    setBusy(true);
    setError("");
    try {
      const res = await api.fireTrigger("inactive_1w");
      setMsg(
        `Fired inactive_1w → ` +
          res.results.map((r) => `${r.channel}:${r.status}`).join(", ")
      );
    } catch (err) {
      setError(err instanceof Error ? err.message : "Fire failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <section className="hero" style={{ paddingTop: 0 }}>
        <p className="eyebrow">Your account</p>
        <h1>Hi {user.first_name || user.username}</h1>
        <p>
          Log in / log out from the header to fire those triggers. Use the tools below for
          WhatsApp number, browser push, and a manual inactive-user demo.
        </p>
      </section>

      <div className="dash-grid">
        <div className="panel stack">
          <h2>Profile for channels</h2>
          <ul className="stat-list">
            <li>
              <span>Email</span>
              <strong>{user.email || "—"}</strong>
            </li>
            <li>
              <span>WhatsApp phone</span>
              <strong>{user.profile?.phone || "not set"}</strong>
            </li>
            <li>
              <span>Web Push id</span>
              <strong>
                {user.profile?.onesignal_player_id
                  ? `${user.profile.onesignal_player_id.slice(0, 10)}…`
                  : "not subscribed"}
              </strong>
            </li>
          </ul>

          <form className="stack" onSubmit={savePhone}>
            <label className="field">
              <span>Phone (E.164)</span>
              <input
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                placeholder="+9198xxxxxxxx"
              />
            </label>
            <button className="btn primary" type="submit" disabled={busy}>
              Save phone
            </button>
          </form>

          <button className="btn ghost" type="button" disabled={busy} onClick={enablePush}>
            Enable Web Push in this browser
          </button>
        </div>

        <div className="panel stack">
          <h2>Try triggers</h2>
          <p className="muted">
            Login and logout already fire automatically. This button manually runs the
            “Not logged in for 1 week” trigger for your user (handy for the walkthrough
            video).
          </p>
          <button className="btn primary" type="button" disabled={busy} onClick={fireInactive}>
            Fire “inactive 1 week”
          </button>
          {user.is_admin ? (
            <Link href="/admin/notifications" className="btn ghost">
              Open Notification Settings
            </Link>
          ) : null}
          {msg ? <p className="ok-banner">{msg}</p> : null}
          {error ? <p className="err-banner">{error}</p> : null}
        </div>
      </div>
    </div>
  );
}
