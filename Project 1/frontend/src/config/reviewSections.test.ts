import { describe, expect, it } from "vitest";

import {
  blockingReviewSectionIds,
  canExportPocArtifacts,
  REVIEW_SECTIONS,
} from "./reviewSections";

const pendingAll = Object.fromEntries(REVIEW_SECTIONS.map((s) => [s.id, "pending" as const])) as Record<
  (typeof REVIEW_SECTIONS)[number]["id"],
  "pending" | "approved"
>;

const approvedAll = Object.fromEntries(REVIEW_SECTIONS.map((s) => [s.id, "approved" as const])) as Record<
  (typeof REVIEW_SECTIONS)[number]["id"],
  "pending" | "approved"
>;

describe("reviewSections export gating", () => {
  it("inactive POC artifact selections do not block export gating", () => {
    const sel = new Set<string>(["raci-workbook", "ms-project-export"]);
    expect(canExportPocArtifacts(sel, pendingAll)).toBe(true);
    expect(blockingReviewSectionIds(sel, pendingAll)).toEqual([]);
  });

  it("requires approvals only for selected POC outputs", () => {
    const sel = new Set<string>(["kickoff-deck"]);
    expect(canExportPocArtifacts(sel, pendingAll)).toBe(false);
    expect(blockingReviewSectionIds(sel, pendingAll).length).toBeGreaterThan(0);
    expect(canExportPocArtifacts(sel, approvedAll)).toBe(true);
  });

  it("does not require timeline approvals when only kickoff POC is selected", () => {
    const sel = new Set<string>(["kickoff-deck"]);
    const a = { ...pendingAll };
    for (const s of REVIEW_SECTIONS) {
      if (s.artifact === "timeline") {
        a[s.id] = "approved";
      }
    }
    expect(canExportPocArtifacts(sel, a)).toBe(false);
    const blocking = blockingReviewSectionIds(sel, a);
    expect(blocking.length).toBeGreaterThan(0);
    expect(blocking.every((id) => id.startsWith("kickoff_"))).toBe(true);
  });
});
