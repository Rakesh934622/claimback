"use client";

import { useState, type FormEvent } from "react";
import type { Facts } from "@/lib/types";

interface FactsReviewProps {
  initialFacts: Facts;
  factPages: Partial<Record<keyof Facts, number | null>>;
  onConfirm: (facts: Facts) => Promise<void> | void;
  onBack: () => void;
}

export default function FactsReview({
  initialFacts,
  factPages,
  onConfirm,
  onBack,
}: FactsReviewProps) {
  const [facts, setFacts] = useState<Facts>(initialFacts);
  const [submitting, setSubmitting] = useState(false);

  function pageBadge(field: keyof Facts) {
    const page = factPages[field];
    return page ? (
      <span className="ml-2 rounded bg-slate-100 px-1.5 py-0.5 text-xs font-normal text-slate-600">
        p. {page}
      </span>
    ) : null;
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onConfirm(facts);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-5 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      <div>
        <h2 className="text-lg font-semibold text-slate-900">
          2. Confirm extracted facts
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Check the dates and rejection reason carefully. Missing fields are
          left blank—please fill in anything the PDFs did not state.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block">
          <span className="text-sm font-medium text-slate-800">
            Policy start date {pageBadge("policy_start")}
          </span>
          <input
            type="date"
            value={facts.policy_start ?? ""}
            onChange={(e) =>
              setFacts({ ...facts, policy_start: e.target.value || null })
            }
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-slate-800">
            Hospital admission date {pageBadge("admission_date")}
          </span>
          <input
            type="date"
            value={facts.admission_date ?? ""}
            onChange={(e) =>
              setFacts({ ...facts, admission_date: e.target.value || null })
            }
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <label className="block sm:col-span-2">
          <span className="text-sm font-medium text-slate-800">
            Stated rejection reason {pageBadge("rejection_reason")}
          </span>
          <input
            type="text"
            value={facts.rejection_reason ?? ""}
            onChange={(e) =>
              setFacts({ ...facts, rejection_reason: e.target.value || null })
            }
            placeholder="e.g. Non-disclosure of pre-existing disease"
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-slate-800">
            Cited policy clause {pageBadge("cited_clause")}
          </span>
          <input
            type="text"
            value={facts.cited_clause ?? ""}
            onChange={(e) =>
              setFacts({ ...facts, cited_clause: e.target.value || null })
            }
            placeholder="e.g. 4.2"
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>

        <label className="block">
          <span className="text-sm font-medium text-slate-800">
            Claim amount (₹) {pageBadge("claim_amount")}
          </span>
          <input
            type="number"
            min={0}
            value={facts.claim_amount ?? ""}
            onChange={(e) =>
              setFacts({
                ...facts,
                claim_amount: e.target.value ? Number(e.target.value) : null,
              })
            }
            placeholder="e.g. 350000"
            className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900"
          />
        </label>
      </div>

      <div className="space-y-2.5 rounded-lg bg-slate-50 p-3.5 text-sm text-slate-800">
        <label className="flex items-center gap-2.5">
          <input
            type="checkbox"
            checked={Boolean(facts.continuous_cover)}
            onChange={(e) =>
              setFacts({ ...facts, continuous_cover: e.target.checked })
            }
            className="h-4 w-4 rounded border-slate-300"
          />
          <span>Cover has been continuous without breaks (including renewals/portability)</span>
        </label>

        <label className="flex items-center gap-2.5">
          <input
            type="checkbox"
            checked={Boolean(facts.fraud_alleged)}
            onChange={(e) =>
              setFacts({ ...facts, fraud_alleged: e.target.checked })
            }
            className="h-4 w-4 rounded border-slate-300"
          />
          <span>The insurer explicitly alleges fraud</span>
        </label>

        <label className="flex items-center gap-2.5">
          <input
            type="checkbox"
            checked={Boolean(facts.accident)}
            onChange={(e) =>
              setFacts({ ...facts, accident: e.target.checked })
            }
            className="h-4 w-4 rounded border-slate-300"
          />
          <span>This admission was due to an accident</span>
        </label>
      </div>

      <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-between">
        <button
          type="button"
          onClick={onBack}
          className="rounded-lg border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
        >
          Back to upload
        </button>
        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-slate-900 px-5 py-2.5 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {submitting ? "Running audit..." : "Confirm & run audit"}
        </button>
      </div>
    </form>
  );
}
