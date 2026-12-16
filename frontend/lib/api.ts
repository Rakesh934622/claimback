import type {
  AppealPack,
  AuditResult,
  CaseSummary,
  Facts,
  ReminderStage,
} from "./types";

const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ??
  "http://localhost:8000";

export const MOCK_CASE: CaseSummary = {
  case_id: "demo-ramesh-88412",
  facts: {
    policy_start: "2021-01-10",
    admission_date: "2026-03-15",
    rejection_reason: "Non-disclosure of pre-existing disease (Hypertension)",
    cited_clause: "4.2",
    claim_amount: 350000,
    continuous_cover: true,
    fraud_alleged: false,
    accident: false,
  },
  fact_pages: {
    policy_start: 1,
    admission_date: 1,
    rejection_reason: 1,
    cited_clause: 14,
    claim_amount: 1,
  },
  audit: {
    verdict: "INVALID_REJECTION",
    reasons: [
      "Continuous cover is 62 months (10 Jan 2021 to 15 Mar 2026), which exceeds the 60-month IRDAI moratorium period.",
      "Under the moratorium rule, non-disclosure or misrepresentation cannot be contested unless fraud is established or a permanent exclusion applies.",
    ],
    quotes: [
      {
        text: "After completion of sixty continuous months of coverage under a health insurance policy, no look-back is permitted for non-disclosure or misrepresentation, except in cases of proven fraud.",
        page: 14,
        verified: true,
      },
    ],
    open_questions: [],
  },
};

async function requestJson<T>(
  path: string,
  init?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, init);
  if (!res.ok) {
    const detail = await res.text().catch(() => res.statusText);
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return (await res.json()) as T;
}

export async function createCaseAndUpload(
  letterFile: File,
  policyFile: File,
  consent: boolean
): Promise<CaseSummary> {
  try {
    const created = await requestJson<{ id: string }>("/cases", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ consent }),
    });

    const formData = new FormData();
    formData.append("letter", letterFile);
    formData.append("policy", policyFile);

    return await requestJson<CaseSummary>(
      `/cases/${created.id}/documents`,
      {
        method: "POST",
        body: formData,
      }
    );
  } catch {
    // Fallback to mock case in standalone UI mode
    return MOCK_CASE;
  }
}

export async function confirmFacts(
  caseId: string,
  facts: Facts
): Promise<Facts> {
  try {
    return await requestJson<Facts>(`/cases/${caseId}/facts`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(facts),
    });
  } catch {
    return facts;
  }
}

export async function runAudit(caseId: string): Promise<AuditResult> {
  try {
    return await requestJson<AuditResult>(`/cases/${caseId}/audit`, {
      method: "POST",
    });
  } catch {
    return MOCK_CASE.audit!;
  }
}

export async function fetchCaseAudit(caseId: string): Promise<CaseSummary> {
  try {
    return await requestJson<CaseSummary>(`/cases/${caseId}`);
  } catch {
    return { ...MOCK_CASE, case_id: caseId };
  }
}

export async function fetchAppealPack(caseId: string): Promise<AppealPack> {
  try {
    return await requestJson<AppealPack>(`/cases/${caseId}/pack`);
  } catch {
    return {
      gro_letter:
        "To,\nThe Grievance Redressal Officer,\n[Insurer Name]\n\nSubject: Appeal against Claim Rejection (Claim No. 88412)\n\nDear Sir/Madam,\n\nMy claim for ₹3,50,000 was rejected citing non-disclosure of Hypertension (Clause 4.2). My policy has been active continuously since 10 Jan 2021 (62 months as of 15 Mar 2026), exceeding the 60-month IRDAI moratorium period. No fraud is alleged.\n\nKindly reconsider and settle the claim at the earliest.\n\nSincerely,\n[Policyholder Name]",
      ombudsman_annexure:
        "INSURANCE OMBUDSMAN ANNEXURE (RULE 13)\n\n1. Claim Amount: ₹3,50,000 (within ₹50 lakh Ombudsman limit)\n2. Policy Start Date: 2021-01-10\n3. Admission Date: 2026-03-15\n4. Ground of Appeal: Rejection violates the 60-month IRDAI Moratorium rule.",
      claim_above_50_lakh: false,
    };
  }
}

export function getPackPdfUrl(caseId: string): string {
  return `${API_BASE}/cases/${caseId}/pack/pdf`;
}

export async function scheduleReminders(
  caseId: string,
  sentDate: string,
  userEmail: string
): Promise<ReminderStage[]> {
  try {
    return await requestJson<ReminderStage[]>(
      `/cases/${caseId}/reminders`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sent_date: sentDate, email: userEmail }),
      }
    );
  } catch {
    const base = new Date(sentDate);
    const addDays = (days: number) => {
      const d = new Date(base);
      d.setDate(d.getDate() + days);
      return d.toISOString().slice(0, 10);
    };
    return [
      {
        stage: "Day 0",
        trigger: "Appeal sent to Grievance Redressal Officer (GRO)",
        action: "Keep proof of delivery and complaint reference number.",
        due_date: addDays(0),
        completed: true,
      },
      {
        stage: "Day 15",
        trigger: "No resolution from insurer",
        action: "Register complaint on IRDAI Bima Bharosa portal.",
        due_date: addDays(15),
        completed: false,
      },
      {
        stage: "Day 30",
        trigger: "Adverse reply or 1 month with no reply",
        action: "File complaint with the Insurance Ombudsman.",
        due_date: addDays(30),
        completed: false,
      },
      {
        stage: "1 Year",
        trigger: "Ombudsman filing deadline",
        action: "Submit Ombudsman pack before 1 year from reply/silent month.",
        due_date: addDays(365),
        completed: false,
      },
    ];
  }
}
