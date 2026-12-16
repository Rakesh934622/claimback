"use client";

import { useEffect, useState } from "react";
import { fetchAppealPack, getPackPdfUrl } from "@/lib/api";

export default function AppealEditor({ caseId }: { caseId: string }) {
  const [groLetter, setGroLetter] = useState("");
  const [ombudsmanAnnexure, setOmbudsmanAnnexure] = useState("");
  const [aboveLimit, setAboveLimit] = useState(false);
  const [activeTab, setActiveTab] = useState<"gro" | "ombudsman">("gro");
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    let active = true;
    fetchAppealPack(caseId).then((pack) => {
      if (!active) return;
      setGroLetter(pack.gro_letter);
      setOmbudsmanAnnexure(pack.ombudsman_annexure);
      setAboveLimit(pack.claim_above_50_lakh);
    });
    return () => {
      active = false;
    };
  }, [caseId]);

  async function handleDownloadPdf() {
    setDownloading(true);
    try {
      const res = await fetch(getPackPdfUrl(caseId), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          gro_letter: groLetter,
          ombudsman_annexure: ombudsmanAnnexure,
        }),
      });
      if (!res.ok) throw new Error("PDF endpoint unavailable");
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `claimback-${caseId}-appeal.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      // Fallback: download as plain text if backend PDF service is offline
      const combined = `${groLetter}\n\n---\n\n${ombudsmanAnnexure}`;
      const blob = new Blob([combined], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `claimback-${caseId}-appeal.txt`;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setDownloading(false);
    }
  }

  return (
    <section className="space-y-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">
            Appeal Pack Editor
          </h2>
          <p className="text-sm text-slate-600">
            Review and edit your letters before downloading.
          </p>
        </div>

        <button
          type="button"
          onClick={handleDownloadPdf}
          disabled={downloading}
          className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
        >
          {downloading ? "Preparing PDF..." : "Download Appeal Pack"}
        </button>
      </div>

      {aboveLimit && (
        <p className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800">
          This claim exceeds ₹50 lakh, which is above the Insurance Ombudsman
          limit. Consider consulting a legal advisor alongside your GRO appeal.
        </p>
      )}

      <div className="flex gap-2 border-b border-slate-200">
        <button
          type="button"
          onClick={() => setActiveTab("gro")}
          className={`border-b-2 px-3 py-2 text-sm font-medium ${
            activeTab === "gro"
              ? "border-slate-900 text-slate-900"
              : "border-transparent text-slate-500 hover:text-slate-700"
          }`}
        >
          GRO Appeal Letter
        </button>
        <button
          type="button"
          onClick={() => setActiveTab("ombudsman")}
          className={`border-b-2 px-3 py-2 text-sm font-medium ${
            activeTab === "ombudsman"
              ? "border-slate-900 text-slate-900"
              : "border-transparent text-slate-500 hover:text-slate-700"
          }`}
        >
          Ombudsman Annexure
        </button>
      </div>

      <textarea
        rows={12}
        value={activeTab === "gro" ? groLetter : ombudsmanAnnexure}
        onChange={(e) =>
          activeTab === "gro"
            ? setGroLetter(e.target.value)
            : setOmbudsmanAnnexure(e.target.value)
        }
        className="w-full rounded-lg border border-slate-300 p-3 font-mono text-xs leading-relaxed text-slate-800 sm:text-sm"
      />
    </section>
  );
}
