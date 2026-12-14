import Link from "next/link";

export default function HomePage() {
  return (
    <section className="hero">
      <p className="eyebrow">Notification control plane</p>
      <h1>One admin table. Three channels.</h1>
      <p>
        Triggers like login, logout, and quiet users fire WhatsApp, email, and
        browser push — templates live in the admin panel, not in Postmark or Meta.
      </p>
      <div className="hero-actions">
        <Link href="/login" className="btn primary">
          Log in
        </Link>
        <Link href="/admin/notifications" className="btn ghost">
          Open Notification Settings
        </Link>
      </div>
    </section>
  );
}
