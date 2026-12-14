"use client";

import { useEffect } from "react";

import { useAuth } from "@/lib/auth";

export function NotifyToast() {
  const { lastNotify, clearNotify } = useAuth();

  useEffect(() => {
    if (!lastNotify?.length) return;
    const t = setTimeout(clearNotify, 7000);
    return () => clearTimeout(t);
  }, [lastNotify, clearNotify]);

  if (!lastNotify?.length) return null;

  return (
    <div className="toast" role="status">
      <strong>Trigger fired</strong>
      <ul>
        {lastNotify.map((n, i) => (
          <li key={`${n.channel}-${i}`}>
            <code>{n.channel}</code> → {n.status}
          </li>
        ))}
      </ul>
      <button type="button" className="btn ghost tiny" onClick={clearNotify}>
        Dismiss
      </button>
    </div>
  );
}
