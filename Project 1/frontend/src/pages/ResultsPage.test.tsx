import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { ResultsLocationState } from "../types/resultsExport";
import { ResultsPage } from "./ResultsPage";

const state: ResultsLocationState = {
  downloadUrl: "blob:mock",
  generatedFiles: ["kickoff_deck.pptx"],
  excludedArtifactIds: ["comms-workbook"],
  confidencePercent: 91,
  assumptionCount: 5,
};

describe("ResultsPage", () => {
  it("lists generated files, excluded selections, and metrics", () => {
    render(
      <MemoryRouter initialEntries={[{ pathname: "/results", state }]}>
        <Routes>
          <Route path="/results" element={<ResultsPage />} />
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByTestId("results-generated-list")).toHaveTextContent("kickoff_deck.pptx");
    expect(screen.getByTestId("results-excluded-list")).toHaveTextContent(/Comms/i);
    expect(screen.getByTestId("results-confidence")).toHaveTextContent("91%");
    expect(screen.getByTestId("results-assumptions")).toHaveTextContent("5");
  });
});
