"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import UploadForm from "@/components/UploadForm";
import FactsReview from "@/components/FactsReview";
import { confirmFacts, runAudit } from "@/lib/api";
import type { CaseSummary, Facts } from "@/lib/types";

export default function HomePage() {
  const router = useRouter();
  const [caseData, setCaseData] = useState<CaseSummary | null>(null);

  async function handleConfirm(updatedFacts: Facts) {
    if (!caseData) return;
    await confirmFacts(caseData.case_id, updatedFacts);
    await runAudit(caseData.case_id);
    router.push(`/cases/${caseData.case_id}`);
  }

  return (
    <main className="min-h-screen bg-slate-50 px-4 py-8 text-slate-900 sm:py-12">
      <div className="mx-auto max-w-2xl space-y-6">
        <header className="space-y-2">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            ClaimBack
          </p>
          <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">
            Check if your health claim rejection is valid
          </h1>
          <p className="text-sm text-slate-600">
            AI reads your documents, deterministic IRDAI rules decide, and every
            policy quote is verified before you see it.
          </p>
        </header>

        {!caseData ? (
          <UploadForm onUploaded={setCaseData} />
        ) : (
          <FactsReview
            initialFacts={caseData.facts}
            factPages={caseData.fact_pages}
            onConfirm={handleConfirm}
            onBack={() => setCaseData(null)}
          />
        )}
      </div>
    </main>
  );
}
