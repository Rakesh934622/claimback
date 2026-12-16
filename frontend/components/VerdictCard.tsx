import type { AuditResult, Verdict } from "@/lib/types";

const VERDICT_STYLES: Record<
  Verdict,
  { label: string; badgeClass: string; borderClass: string }
> = {
  INVALID_REJECTION: {
    label: "Invalid Rejection",
    badgeClass: "bg-emerald-100 text-emerald-800",
    borderClass: "border-emerald-200",
  },
  LIKELY_VALID: {
    label: "Likely Valid Rejection",
    badgeClass: "bg-amber-100 text-amber-800",
    borderClass: "border-amber-200",
  },
  NEEDS_MORE_EVIDENCE: {
    label: "Needs More Evidence",
    badgeClass: "bg-slate-200 text-slate-800",
    borderClass: "border-slate-300",
  },
};

export default function VerdictCard({ audit }: { audit: AuditResult }) {
  const style = VERDICT_STYLES[audit.verdict];

  return (
    <section
      className={`space-y-4 rounded-xl border bg-white p-5 shadow-sm sm:p-6 ${style.borderClass}`}
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span
          className={`inline-flex items-center rounded-full px-3 py-1 text-xs font-semibold ${style.badgeClass}`}
        >
          {style.label}
        </span>
        <span className="text-xs text-slate-500">
          Rule-based audit (not legal advice)
        </span>
      </div>

      <div className="space-y-2">
        <h2 className="text-base font-semibold text-slate-900">Reasons</h2>
        <ul className="list-disc space-y-1.5 pl-5 text-sm text-slate-700">
          {audit.reasons.map((reason, idx) => (
            <li key={idx}>{reason}</li>
          ))}
        </ul>
      </div>

      {audit.open_questions.length > 0 && (
        <div className="rounded-lg bg-slate-50 p-3.5">
          <h3 className="text-sm font-semibold text-slate-900">
            Open questions to verify
          </h3>
          <ul className="mt-1.5 list-disc space-y-1 pl-5 text-sm text-slate-700">
            {audit.open_questions.map((q, idx) => (
              <li key={idx}>{q}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
