/** JSON shape returned by `POST /api/parse-charter` (Pydantic `model_dump(mode="json")`). */

export type ExcelValueKind =
  | "empty"
  | "string"
  | "number"
  | "date"
  | "bool"
  | "other";

export type FactProvenanceJson = {
  field_id: string;
  sheet: string;
  range_a1: string;
  anchor_a1: string;
  raw_display: string | null;
  excel_value_kind: ExcelValueKind;
  coerced_date: string | null;
};

export type SourceFactsJson = {
  project_name: string | null;
  budget_capital_by_fy: string | null;
  budget_expense_by_fy: string | null;
  budget_year0_by_fy: string | null;
  budget_investments_by_fy: string | null;
  project_npv: string | null;
  five_year_rm_impact: string | null;
  irr: string | null;
  payback_years: string | null;
  portfolio: string | null;
  submitted_by: string | null;
  solution_owner: string | null;
  eit_vp: string | null;
  project_start_date: string | null;
  project_end_date: string | null;
  health_indicator: string | null;
  category: string | null;
  out_of_support_date: string | null;
  project_description: string | null;
  risk_of_not_doing: string | null;
};

export type CharterParseResponse = {
  source_facts: SourceFactsJson;
  missing_field_ids: string[];
  warnings: string[];
  provenance: Record<string, FactProvenanceJson>;
};
