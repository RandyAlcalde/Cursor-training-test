import type { SourceFactsJson } from "../types/charterParse";

export type SourceFactFieldId = keyof SourceFactsJson;

/** Display order aligned with official charter manifest (read-only labels for preview). */
export const SOURCE_FACT_FIELDS: readonly { id: SourceFactFieldId; label: string }[] = [
  { id: "project_name", label: "Project name" },
  { id: "budget_capital_by_fy", label: "Budget — capital by FY" },
  { id: "budget_expense_by_fy", label: "Budget — expense by FY" },
  { id: "budget_year0_by_fy", label: "Budget — year 0 by FY" },
  { id: "budget_investments_by_fy", label: "Budget — investments by FY" },
  { id: "project_npv", label: "Project NPV" },
  { id: "five_year_rm_impact", label: "Five-year R&M impact" },
  { id: "irr", label: "IRR" },
  { id: "payback_years", label: "Payback (years)" },
  { id: "portfolio", label: "Portfolio" },
  { id: "submitted_by", label: "Submitted by" },
  { id: "solution_owner", label: "Solution owner" },
  { id: "eit_vp", label: "EIT VP" },
  { id: "project_start_date", label: "Project start date" },
  { id: "project_end_date", label: "Project end date" },
  { id: "health_indicator", label: "Health indicator" },
  { id: "category", label: "Category" },
  { id: "out_of_support_date", label: "Out of support date" },
  { id: "project_description", label: "Project description" },
  { id: "risk_of_not_doing", label: "Risk of not doing" },
];
