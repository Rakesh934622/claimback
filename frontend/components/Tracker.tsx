"use client";

import { useState, type FormEvent } from "react";
import { scheduleReminders } from "@/lib/api";
import type { ReminderStage } from "@/lib/types";

export default function Tracker({ caseId }: { caseId: string }) {
  const [sentDate, setSentDate] = useState(
    new Date().toISOString().slice(0, 10)
  );
  const [email, setEmail] = useState("");
  const [stages, setStages] = useState<ReminderStage[]>([]);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    setSaving(true);
    setMessage(null);
    try {
      const result = await scheduleReminders(caseId, sentDate, email);
      setStages(result);
      setMessage("Escalation schedule saved.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      <div>
        <h2 className="text-lg font-semibold text-slate-900">
          Escalation &amp; Deadline Tracker
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Record the date you sent your GRO appeal to track IRDAI Bima Bharosa
          and Insurance Ombudsman deadlines.
        </p>
      </div>

      <form onSubmit={handleSave} className="grid gap-3 sm:grid-cols-3">
        <label className="block">
          <span className="text-xs font-medium text-slate-700">
            GRO send date (Day 0)
          </span>
          <input
            type="date"
            required
            value={sentDate}
            onChange={(e) => setSentDate(e.target.value)}
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <label className="block">
          <span className="text-xs font-medium text-slate-700">
            Your email (for reminders)
          </span>
          <input
            type="email"
            required
            placeholder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <div className="flex items-end">
          <button
            type="submit"
            disabled={saving}
            className="w-full rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {saving ? "Saving..." : "Set reminders"}
          </button>
        </div>
      </form>

      {message && (
        <p className="text-xs font-medium text-emerald-700">{message}</p>
      )}

      {stages.length > 0 && (
        <ol className="space-y-2.5 pt-2">
          {stages.map((item) => (
            <li
              key={item.stage}
              className="flex flex-col justify-between gap-1 rounded-lg border border-slate-200 bg-slate-50 p-3 sm:flex-row sm:items-center"
            >
              <div>
                <p className="text-sm font-semibold text-slate-900">
                  {item.stage} — {item.trigger}
                </p>
                <p className="text-xs text-slate-600">{item.action}</p>
              </div>
              <span className="shrink-0 rounded bg-white px-2.5 py-1 text-xs font-medium text-slate-700 ring-1 ring-slate-200">
                {item.due_date}
              </span>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
