"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { useAuth } from "@/lib/auth";

const links = [
  { href: "/", label: "Home" },
  { href: "/app", label: "Dashboard" },
  { href: "/admin/notifications", label: "Notification Settings", admin: true },
];

export function Shell({ children }: { children: React.ReactNode }) {
  const { user, loading, logout } = useAuth();
  const pathname = usePathname();

  return (
    <div className="shell">
      <header className="topbar">
        <Link href="/" className="brand">
          <span className="brand-mark">SC</span>
          <span className="brand-text">
            Starclinch
            <em>Notify</em>
          </span>
        </Link>

        <nav className="nav">
          {links
            .filter((l) => !l.admin || user?.is_admin)
            .map((l) => (
              <Link
                key={l.href}
                href={l.href}
                className={pathname === l.href || pathname.startsWith(l.href + "/") ? "active" : ""}
              >
                {l.label}
              </Link>
            ))}
        </nav>

        <div className="top-actions">
          {loading ? (
            <span className="muted">…</span>
          ) : user ? (
            <>
              <span className="who">
                {user.first_name || user.username}
                {user.is_admin ? <span className="pill">admin</span> : null}
              </span>
              <button type="button" className="btn ghost" onClick={() => logout()}>
                Log out
              </button>
            </>
          ) : (
            <>
              <Link href="/login" className="btn ghost">
                Log in
              </Link>
              <Link href="/register" className="btn primary">
                Create account
              </Link>
            </>
          )}
        </div>
      </header>
      <main className="main">{children}</main>
      <footer className="footer">
        <span>Starclinch assignment · WhatsApp · Email · Web Push</span>
      </footer>
    </div>
  );
}
