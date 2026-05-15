/**
 * Review workspace sections for POC outputs (kickoff + timeline).
 * Grouped for UX; maps to artifact gating for export readiness.
 */

export type ReviewArtifactKind = "kickoff" | "timeline";

export type ReviewSectionId =
  | "kickoff_overview"
  | "kickoff_schedule"
  | "kickoff_budget"
  | "kickoff_risks"
  | "kickoff_org"
  | "kickoff_cadences"
  | "kickoff_next_steps"
  | "timeline_rows"
  | "timeline_assumptions";

export type ReviewSectionMeta = {
  id: ReviewSectionId;
  label: string;
  artifact: ReviewArtifactKind;
};

export const REVIEW_SECTIONS: readonly ReviewSectionMeta[] = [
  { id: "kickoff_overview", label: "Kickoff — Overview", artifact: "kickoff" },
  { id: "kickoff_schedule", label: "Kickoff — Schedule summary", artifact: "kickoff" },
  { id: "kickoff_budget", label: "Kickoff — Budget overview", artifact: "kickoff" },
  { id: "kickoff_risks", label: "Kickoff — Key risks", artifact: "kickoff" },
  { id: "kickoff_org", label: "Kickoff — Organization", artifact: "kickoff" },
  { id: "kickoff_cadences", label: "Kickoff — Cadences", artifact: "kickoff" },
  { id: "kickoff_next_steps", label: "Kickoff — Next steps", artifact: "kickoff" },
  { id: "timeline_rows", label: "Timeline — Rows", artifact: "timeline" },
  { id: "timeline_assumptions", label: "Timeline — Comments / assumptions", artifact: "timeline" },
] as const;

/** POC artifact ids that require section approvals when selected. */
export const POC_ARTIFACT_BY_KIND: Record<ReviewArtifactKind, "kickoff-deck" | "detailed-timeline"> = {
  kickoff: "kickoff-deck",
  timeline: "detailed-timeline",
};

export function reviewSectionsForExportGate(
  selectedArtifactIds: ReadonlySet<string>
): ReviewSectionMeta[] {
  return REVIEW_SECTIONS.filter((s) => {
    const pocId = POC_ARTIFACT_BY_KIND[s.artifact];
    return selectedArtifactIds.has(pocId);
  });
}

export function blockingReviewSectionIds(
  selectedArtifactIds: ReadonlySet<string>,
  approvals: Readonly<Record<ReviewSectionId, "pending" | "approved">>
): ReviewSectionId[] {
  return reviewSectionsForExportGate(selectedArtifactIds)
    .filter((s) => approvals[s.id] !== "approved")
    .map((s) => s.id);
}

export function canExportPocArtifacts(
  selectedArtifactIds: ReadonlySet<string>,
  approvals: Readonly<Record<ReviewSectionId, "pending" | "approved">>
): boolean {
  return blockingReviewSectionIds(selectedArtifactIds, approvals).length === 0;
}
