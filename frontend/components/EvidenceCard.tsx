import type { Quote } from "@/lib/types";

export default function EvidenceCard({ quote }: { quote: Quote }) {
  // Never display an unverified policy quote
  if (!quote.verified) {
    return null;
  }

  return (
    <article className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-2 flex items-center justify-between gap-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-emerald-700">
          Verified Policy Clause
        </span>
        <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">
          Page {quote.page}
        </span>
      </div>
      <blockquote className="border-l-2 border-slate-300 pl-3 text-sm leading-relaxed text-slate-800">
        &ldquo;{quote.text}&rdquo;
      </blockquote>
    </article>
  );
}
