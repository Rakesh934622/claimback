"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import VerdictCard from "@/components/VerdictCard";
import EvidenceCard from "@/components/EvidenceCard";
import AppealEditor from "@/components/AppealEditor";
import Tracker from "@/components/Tracker";
import { fetchCaseAudit } from "@/lib/api";
import type { CaseSummary } from "@/lib/types";

function CaseContent() {
  const params = useParams<{ id: string }>();
  const caseId = params?.id ?? "demo";
  const [data, setData] = useState<CaseSummary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    fetchCaseAudit(caseId)
      .then((res) => {
        if (active) setData(res);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [caseId]);

  const verifiedQuotes =
    data?.audit?.quotes.filter((q) => q.verified) ?? [];

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900 sm:py-12">
      <div className="mx-auto max-w-3xl space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
              Case Audit · {caseId}
            </p>
            <h1 className="text-2xl font-bold tracking-tight">
              Audit Verdict &amp; Verified Evidence
            </h1>
          </div>
          <Link
            href="/"
            className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100"
          >
            New check
          </Link>
        </div>

        {loading && (
          <p className="rounded-xl border border-slate-200 bg-white p-5 text-sm text-slate-600">
            Loading audit results...
          </p>
        )}

        {!loading && data?.audit && (
          <>
            <VerdictCard audit={data.audit} />

            <section className="space-y-3">
              <h2 className="text-base font-semibold text-slate-900">
                Verified Policy Evidence
              </h2>
              {verifiedQuotes.length > 0 ? (
                <div className="space-y-3">
                  {verifiedQuotes.map((quote, idx) => (
                    <EvidenceCard key={idx} quote={quote} />
                  ))}
                </div>
              ) : (
                <p className="rounded-xl border border-slate-200 bg-white p-4 text-sm text-slate-600">
                  No verified policy quotes were available for this case.
                </p>
              )}
            </section>

            <AppealEditor caseId={caseId} />

            <Tracker caseId={caseId} />
          </>
        )}
      </div>
    </main>
  );
}

export default function CasePage() {
  return (
    <Suspense
      fallback={
        <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900">
          <div className="mx-auto max-w-3xl rounded-xl border border-slate-200 bg-white p-5 text-sm text-slate-600">
            Loading case...
          </div>
        </main>
      }
    >
      <CaseContent />
    </Suspense>
  );
}
