"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { AdminTable } from "@/components/AdminTable";
import { api } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import type { NotificationLog } from "@/lib/types";

export default function AdminNotificationsPage() {
  const { user, loading } = useAuth();
  const router = useRouter();
  const [logs, setLogs] = useState<NotificationLog[]>([]);

  useEffect(() => {
    if (loading) return;
    if (!user) {
      router.replace("/login");
      return;
    }
    if (!user.is_admin) {
      router.replace("/app");
    }
  }, [user, loading, router]);

  useEffect(() => {
    if (!user?.is_admin) return;
    api
      .logs()
      .then(setLogs)
      .catch(() => setLogs([]));
  }, [user]);

  if (loading || !user?.is_admin) {
    return <p className="muted">Checking admin access…</p>;
  }

  return (
    <div className="stack">
      <section className="hero" style={{ paddingTop: 0 }}>
        <p className="eyebrow">Admin</p>
        <h1>Notification Settings</h1>
        <p>
          Create, edit, test, and toggle WhatsApp / Email / Web Push templates without
          leaving this screen.
        </p>
      </section>

      <div className="panel">
        <AdminTable />
      </div>

      <div className="panel stack">
        <div className="admin-toolbar">
          <h2 style={{ margin: 0 }}>Recent delivery log</h2>
          <Link href="/app" className="btn ghost tiny">
            Back to dashboard
          </Link>
        </div>
        {logs.length === 0 ? (
          <p className="muted">No sends yet — log in or hit Test send.</p>
        ) : (
          <ul className="logs">
            {logs.slice(0, 20).map((l) => (
              <li key={l.id}>
                <strong>{l.trigger_slug || "—"}</strong> · {l.channel} · {l.status}
                <span className="muted"> · {new Date(l.created_at).toLocaleString()}</span>
                {l.error ? <div className="err-banner" style={{ marginTop: 6 }}>{l.error}</div> : null}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
