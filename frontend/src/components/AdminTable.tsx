"use client";

import { useCallback, useEffect, useState } from "react";

import { api } from "@/lib/api";
import type { Channel, ChannelTemplate, TriggerRow } from "@/lib/types";

import { TemplateEditor } from "./TemplateEditor";

function Cell({
  template,
  triggerName,
  onChange,
}: {
  template: ChannelTemplate | null;
  triggerName: string;
  onChange: (t: ChannelTemplate) => void;
}) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);

  if (!template) {
    return <td className="cell empty">—</td>;
  }

  async function toggle() {
    setBusy(true);
    try {
      const updated = await api.toggleTemplate(template!.id);
      onChange(updated);
    } finally {
      setBusy(false);
    }
  }

  const preview =
    template.channel === "email"
      ? template.subject || template.body
      : template.channel === "webpush"
        ? template.title || template.body
        : template.body;

  return (
    <td className={`cell ${template.is_enabled ? "on" : "off"}`}>
      <div className="cell-inner">
        <p className="preview">{preview?.slice(0, 72) || "No template yet"}</p>
        <div className="cell-actions">
          <button type="button" className="btn tiny" onClick={() => setOpen(true)}>
            {preview ? "Edit" : "Create"}
          </button>
          <button
            type="button"
            className={`toggle ${template.is_enabled ? "is-on" : ""}`}
            disabled={busy}
            onClick={toggle}
            aria-pressed={template.is_enabled}
            title="Turn channel on/off"
          >
            <span />
          </button>
        </div>
        {template.channel === "whatsapp" && template.provider_status ? (
          <span className={`status-dot ${template.provider_status}`}>
            {template.provider_status}
          </span>
        ) : null}
      </div>
      {open ? (
        <TemplateEditor
          template={template}
          triggerName={triggerName}
          onClose={() => setOpen(false)}
          onSaved={(t) => {
            onChange(t);
          }}
        />
      ) : null}
    </td>
  );
}

export function AdminTable() {
  const [rows, setRows] = useState<TriggerRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showAdd, setShowAdd] = useState(false);
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await api.triggers();
      setRows(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function patchCell(triggerId: number, channel: Channel, tmpl: ChannelTemplate) {
    setRows((prev) =>
      prev.map((r) =>
        r.id === triggerId
          ? {
              ...r,
              [channel]: tmpl,
            }
          : r
      )
    );
  }

  async function addTrigger(e: React.FormEvent) {
    e.preventDefault();
    try {
      const row = await api.createTrigger({
        name,
        slug: slug || name.toLowerCase().replace(/\s+/g, "_"),
      });
      setRows((prev) => [...prev, row].sort((a, b) => a.name.localeCompare(b.name)));
      setShowAdd(false);
      setName("");
      setSlug("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create trigger");
    }
  }

  if (loading) return <p className="muted">Loading triggers…</p>;
  if (error) return <p className="err-banner">{error}</p>;

  return (
    <div className="admin-wrap">
      <div className="admin-toolbar">
        <p className="muted">
          One row = one trigger. Each cell is the WhatsApp / Email / Web Push template.
        </p>
        <button type="button" className="btn primary" onClick={() => setShowAdd((v) => !v)}>
          Add trigger
        </button>
      </div>

      {showAdd ? (
        <form className="add-trigger" onSubmit={addTrigger}>
          <label className="field">
            <span>Name</span>
            <input value={name} onChange={(e) => setName(e.target.value)} required />
          </label>
          <label className="field">
            <span>Slug</span>
            <input
              value={slug}
              onChange={(e) => setSlug(e.target.value)}
              placeholder="order_placed"
            />
          </label>
          <button type="submit" className="btn primary">
            Create row
          </button>
        </form>
      ) : null}

      <div className="table-scroll">
        <table className="notif-table">
          <thead>
            <tr>
              <th>Trigger</th>
              <th>WhatsApp</th>
              <th>Email</th>
              <th>Web Push</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                <td className="trigger-col">
                  <strong>{row.name}</strong>
                  <code>{row.slug}</code>
                  {row.description ? <span className="desc">{row.description}</span> : null}
                </td>
                <Cell
                  template={row.whatsapp}
                  triggerName={row.name}
                  onChange={(t) => patchCell(row.id, "whatsapp", t)}
                />
                <Cell
                  template={row.email}
                  triggerName={row.name}
                  onChange={(t) => patchCell(row.id, "email", t)}
                />
                <Cell
                  template={row.webpush}
                  triggerName={row.name}
                  onChange={(t) => patchCell(row.id, "webpush", t)}
                />
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
