export const ARTIFACT_OPTIONS = [
  { id: "kickoff-deck", label: "Kickoff deck", activeInPoc: true },
  { id: "detailed-timeline", label: "Detailed timeline", activeInPoc: true },
  { id: "ms-project-export", label: "MS Project export", activeInPoc: false },
  { id: "funding-allocation-engine", label: "Funding allocation engine", activeInPoc: false },
  { id: "forecast-hours-workbook", label: "Forecast hours workbook", activeInPoc: false },
  { id: "comms-workbook", label: "Comms workbook", activeInPoc: false },
  { id: "raci-workbook", label: "RACI workbook", activeInPoc: false },
  { id: "purchase-orders-tracker", label: "Purchase Orders tracker", activeInPoc: false },
] as const;

export type ArtifactRow = (typeof ARTIFACT_OPTIONS)[number];
export type ArtifactId = ArtifactRow["id"];
