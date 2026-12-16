"use client";

import { useState, type FormEvent } from "react";
import type { CaseSummary } from "@/lib/types";
import { createCaseAndUpload } from "@/lib/api";

interface UploadFormProps {
  onUploaded: (caseData: CaseSummary) => void;
}

function isPdf(file: File | null): file is File {
  if (!file) return false;
  return (
    file.type === "application/pdf" ||
    file.name.toLowerCase().endsWith(".pdf")
  );
}

export default function UploadForm({ onUploaded }: UploadFormProps) {
  const [letterFile, setLetterFile] = useState<File | null>(null);
  const [policyFile, setPolicyFile] = useState<File | null>(null);
  const [consent, setConsent] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);

    if (!isPdf(letterFile) || !isPdf(policyFile)) {
      setError(
        "Please upload both documents as readable PDF files (.pdf)."
      );
      return;
    }
    if (!consent) {
      setError("Please confirm consent before uploading your documents.");
      return;
    }

    setLoading(true);
    try {
      const result = await createCaseAndUpload(
        letterFile,
        policyFile,
        consent
      );
      onUploaded(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Upload failed. Please check your files and try again."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-5 rounded-xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6"
    >
      <div>
        <h2 className="text-lg font-semibold text-slate-900">
          1. Upload your claim documents
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Upload your rejection (or short-settlement) letter and your health
          insurance policy wording PDF.
        </p>
      </div>

      <div className="space-y-4">
        <label className="block">
          <span className="block text-sm font-medium text-slate-800">
            Rejection or settlement letter (PDF)
          </span>
          <input
            type="file"
            accept="application/pdf,.pdf"
            onChange={(e) => setLetterFile(e.target.files?.[0] ?? null)}
            className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-700 file:mr-3 file:rounded-md file:border-0 file:bg-slate-900 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-white hover:file:bg-slate-700"
          />
        </label>

        <label className="block">
          <span className="block text-sm font-medium text-slate-800">
            Policy wording document (PDF)
          </span>
          <input
            type="file"
            accept="application/pdf,.pdf"
            onChange={(e) => setPolicyFile(e.target.files?.[0] ?? null)}
            className="mt-1.5 block w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-sm text-slate-700 file:mr-3 file:rounded-md file:border-0 file:bg-slate-900 file:px-3 file:py-1.5 file:text-xs file:font-medium file:text-white hover:file:bg-slate-700"
          />
        </label>
      </div>

      <label className="flex items-start gap-3 rounded-lg bg-slate-50 p-3 text-sm text-slate-700">
        <input
          type="checkbox"
          checked={consent}
          onChange={(e) => setConsent(e.target.checked)}
          className="mt-1 h-4 w-4 rounded border-slate-300 text-slate-900"
        />
        <span>
          I consent to ClaimBack extracting text from these PDFs (document text
          is sent to an AI provider to read key dates and clauses). You can
          delete your case at any time.
        </span>
      </label>

      {error && (
        <p
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          {error}
        </p>
      )}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-lg bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:opacity-50"
      >
        {loading ? "Reading documents..." : "Extract facts"}
      </button>

      <p className="text-xs text-slate-500">
        Note: ClaimBack provides structured policy and IRDAI rule checks, not
        legal advice.
      </p>
    </form>
  );
}
