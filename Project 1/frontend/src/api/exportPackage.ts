import type { SourceFactsJson } from "../types/charterParse";
import type { ReviewSectionId } from "../config/reviewSections";

export type ExportPackageMetrics = {
  overall_confidence_percent: number;
  assumption_count: number;
};

export type ExportPackagePayload = {
  session_id: string;
  selected_artifact_ids: string[];
  source_facts: SourceFactsJson;
  section_overrides: Record<ReviewSectionId, string>;
  timeline_rows: unknown[];
  approvals: Record<ReviewSectionId, "pending" | "approved">;
  metrics: ExportPackageMetrics;
};

export type ParsedExportResponse = {
  blob: Blob;
  generatedFiles: string[];
  excludedArtifactIds: string[];
  confidencePercent: number;
  assumptionCount: number;
};

function readHeader(res: Response, name: string): string {
  return res.headers.get(name) ?? res.headers.get(name.toLowerCase()) ?? "";
}

export async function postExportPackage(payload: ExportPackagePayload): Promise<ParsedExportResponse> {
  const res = await fetch("/api/export/package", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Export failed (${res.status})`);
  }
  const blob = await res.blob();
  const gen = readHeader(res, "X-Generated-Files");
  const excl = readHeader(res, "X-Excluded-Artifacts");
  const conf = readHeader(res, "X-Confidence-Percent");
  const asum = readHeader(res, "X-Assumption-Count");
  return {
    blob,
    generatedFiles: gen ? gen.split(",").map((s) => s.trim()).filter(Boolean) : [],
    excludedArtifactIds: excl ? excl.split(",").map((s) => s.trim()).filter(Boolean) : [],
    confidencePercent: conf ? Number(conf) : 0,
    assumptionCount: asum ? Number(asum) : 0,
  };
}
