export type Verdict =
  | "INVALID_REJECTION"
  | "LIKELY_VALID"
  | "NEEDS_MORE_EVIDENCE";

export interface Facts {
  policy_start: string | null;
  admission_date: string | null;
  rejection_reason: string | null;
  cited_clause: string | null;
  claim_amount: number | null;
  continuous_cover: boolean | null;
  fraud_alleged: boolean | null;
  accident: boolean | null;
}

export interface Quote {
  text: string;
  page: number;
  verified: boolean;
}

export interface AuditResult {
  verdict: Verdict;
  reasons: string[];
  quotes: Quote[];
  open_questions: string[];
}

export interface CaseSummary {
  case_id: string;
  facts: Facts;
  fact_pages: Partial<Record<keyof Facts, number | null>>;
  audit?: AuditResult;
}

export interface AppealPack {
  gro_letter: string;
  ombudsman_annexure: string;
  claim_above_50_lakh: boolean;
}

export interface ReminderStage {
  stage: string;
  trigger: string;
  action: string;
  due_date: string;
  completed: boolean;
}
