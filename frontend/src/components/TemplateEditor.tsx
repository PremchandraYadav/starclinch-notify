"use client";

import { useState } from "react";

import { api } from "@/lib/api";
import type { Channel, ChannelTemplate } from "@/lib/types";

type Props = {
  template: ChannelTemplate;
  triggerName: string;
  onClose: () => void;
  onSaved: (t: ChannelTemplate) => void;
};

const channelLabel: Record<Channel, string> = {
  whatsapp: "WhatsApp",
  email: "Email",
  webpush: "Web Push",
};

export function TemplateEditor({ template, triggerName, onClose, onSaved }: Props) {
  const [title, setTitle] = useState(template.title);
  const [subject, setSubject] = useState(template.subject);
  const [body, setBody] = useState(template.body);
  const [providerName, setProviderName] = useState(template.provider_template_name);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const [recipient, setRecipient] = useState("");
  const [error, setError] = useState("");

  async function save() {
    setBusy(true);
    setError("");
    try {
      const updated = await api.updateTemplate(template.id, {
        title,
        subject,
        body,
        provider_template_name: providerName,
      });
      onSaved(updated);
      setMsg("Saved.");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Save failed");
    } finally {
      setBusy(false);
    }
  }

  async function sync() {
    setBusy(true);
    setError("");
    try {
      const updated = await api.syncTemplate(template.id);
      onSaved(updated);
      setMsg(`Sync → ${updated.provider_status}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Sync failed");
    } finally {
      setBusy(false);
    }
  }

  async function test() {
    setBusy(true);
    setError("");
    try {
      const log = await api.testTemplate(template.id, recipient || undefined);
      setMsg(`Test ${log.status}${log.error ? `: ${log.error}` : ""}`);
      if (log.status === "dry_run") {
        setMsg(
          `Dry run OK — payload logged on server. Turn off NOTIFICATION_DRY_RUN + add API keys for real delivery.`
        );
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Test failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()} role="dialog">
        <header className="modal-head">
          <div>
            <p className="eyebrow">{channelLabel[template.channel]} template</p>
            <h2>{triggerName}</h2>
          </div>
          <button type="button" className="btn ghost" onClick={onClose}>
            Close
          </button>
        </header>

        <div className="modal-body stack">
          {template.channel === "email" && (
            <label className="field">
              <span>Subject</span>
              <input value={subject} onChange={(e) => setSubject(e.target.value)} />
            </label>
          )}

          {template.channel === "webpush" && (
            <label className="field">
              <span>Title</span>
              <input value={title} onChange={(e) => setTitle(e.target.value)} />
            </label>
          )}

          {template.channel === "whatsapp" && (
            <label className="field">
              <span>Provider template name</span>
              <input
                value={providerName}
                onChange={(e) => setProviderName(e.target.value)}
                placeholder="login_whatsapp"
              />
            </label>
          )}

          <label className="field">
            <span>Body</span>
            <textarea
              rows={6}
              value={body}
              onChange={(e) => setBody(e.target.value)}
              placeholder="Hi {{first_name}}…"
            />
          </label>

          <p className="hint">
            Variables: <code>{"{{username}}"}</code> <code>{"{{email}}"}</code>{" "}
            <code>{"{{first_name}}"}</code> <code>{"{{phone}}"}</code>
          </p>

          <label className="field">
            <span>Test recipient (optional override)</span>
            <input
              value={recipient}
              onChange={(e) => setRecipient(e.target.value)}
              placeholder={
                template.channel === "whatsapp"
                  ? "+91…"
                  : template.channel === "email"
                    ? "you@example.com"
                    : "OneSignal player id"
              }
            />
          </label>

          {msg ? <p className="ok-banner">{msg}</p> : null}
          {error ? <p className="err-banner">{error}</p> : null}
        </div>

        <footer className="modal-foot">
          {template.channel === "whatsapp" ? (
            <button type="button" className="btn ghost" disabled={busy} onClick={sync}>
              Sync ({template.provider_status})
            </button>
          ) : (
            <span />
          )}
          <div className="row-gap">
            <button type="button" className="btn ghost" disabled={busy} onClick={test}>
              Test send
            </button>
            <button type="button" className="btn primary" disabled={busy} onClick={save}>
              Save
            </button>
          </div>
        </footer>
      </div>
    </div>
  );
}
