import { SOURCE_FACT_FIELDS } from "../config/sourceFactFields";
import type { CharterParseResponse, SourceFactsJson } from "../types/charterParse";

const NULL_FACTS: SourceFactsJson = {
  project_name: null,
  budget_capital_by_fy: null,
  budget_expense_by_fy: null,
  budget_year0_by_fy: null,
  budget_investments_by_fy: null,
  project_npv: null,
  five_year_rm_impact: null,
  irr: null,
  payback_years: null,
  portfolio: null,
  submitted_by: null,
  solution_owner: null,
  eit_vp: null,
  project_start_date: null,
  project_end_date: null,
  health_indicator: null,
  category: null,
  out_of_support_date: null,
  project_description: null,
  risk_of_not_doing: null,
};

export const EMPTY_WORKBOOK_PARSE: CharterParseResponse = {
  source_facts: NULL_FACTS,
  missing_field_ids: SOURCE_FACT_FIELDS.map((f) => f.id),
  warnings: [],
  provenance: {},
};

export const SAMPLE_PARSE: CharterParseResponse = {
  source_facts: {
    ...NULL_FACTS,
    project_name: "Phoenix",
    portfolio: "Digital",
    project_description: "Scope line one.",
  },
  missing_field_ids: SOURCE_FACT_FIELDS.map((f) => f.id).filter(
    (id) => !["project_name", "portfolio", "project_description"].includes(id)
  ),
  warnings: [],
  provenance: {},
};

export const WARNINGS_PARSE: CharterParseResponse = {
  ...SAMPLE_PARSE,
  warnings: ["project_start_date: could not parse date from cell value ('TBD')."],
};
