import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { ARTIFACT_OPTIONS } from "../config/artifacts";
import { SessionProvider } from "../context/SessionContext";
import { WorkflowProvider } from "../context/WorkflowContext";
import { EMPTY_WORKBOOK_PARSE, SAMPLE_PARSE, WARNINGS_PARSE } from "../test/parseFixtures";
import { server } from "../test/server";
import { PreviewPage } from "./PreviewPage";
import { UploadPage } from "./UploadPage";

const XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

function renderWorkflow(initialPath = "/preview") {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <WorkflowProvider>
        <SessionProvider>
          <Routes>
            <Route path="/" element={<UploadPage />} />
            <Route path="/preview" element={<PreviewPage />} />
          </Routes>
        </SessionProvider>
      </WorkflowProvider>
    </MemoryRouter>
  );
}

async function uploadAndContinue(
  user: ReturnType<typeof userEvent.setup>,
  options?: { selectAllArtifacts?: boolean }
) {
  renderWorkflow("/");
  const input = screen.getByLabelText(/upload project charter/i);
  await user.upload(input, new File(["PK"], "charter.xlsx", { type: XLSX_TYPE }));
  if (options?.selectAllArtifacts) {
    await user.click(screen.getByRole("button", { name: /select all/i }));
  }
  await user.click(screen.getByRole("link", { name: /continue workflow/i }));
}

describe("PreviewPage", () => {
  it("renders extracted source facts after a valid upload and parse", async () => {
    const user = userEvent.setup();
    server.use(http.post("/api/parse-charter", async () => HttpResponse.json(SAMPLE_PARSE)));
    await uploadAndContinue(user);
    expect(await screen.findByTestId("fact-display-project_name")).toHaveTextContent("Phoenix");
    expect(screen.getByTestId("fact-display-portfolio")).toHaveTextContent("Digital");
  });

  it("shows blank charter fields as missing gaps, not as structural errors", async () => {
    const user = userEvent.setup();
    server.use(http.post("/api/parse-charter", async () => HttpResponse.json(EMPTY_WORKBOOK_PARSE)));
    await uploadAndContinue(user);
    await screen.findByTestId("missing-fields");
    expect(screen.queryByTestId("parse-structural-error")).not.toBeInTheDocument();
    const missing = screen.getByTestId("missing-fields");
    expect(within(missing).getAllByRole("listitem").length).toBeGreaterThan(0);
  });

  it("renders parse warnings visibly", async () => {
    const user = userEvent.setup();
    server.use(http.post("/api/parse-charter", async () => HttpResponse.json(WARNINGS_PARSE)));
    await uploadAndContinue(user);
    const region = await screen.findByRole("region", { name: /parse warnings/i });
    expect(region).toBeVisible();
    expect(region.textContent).toMatch(/project_start_date|TBD/i);
  });

  it("session state retains source facts and selected artifacts from the workflow", async () => {
    const user = userEvent.setup();
    server.use(http.post("/api/parse-charter", async () => HttpResponse.json(SAMPLE_PARSE)));
    await uploadAndContinue(user, { selectAllArtifacts: true });
    await screen.findByTestId("session-parse-project_name");
    expect(screen.getByTestId("session-parse-project_name")).toHaveTextContent("Phoenix");
    expect(screen.getByTestId("session-selected-artifact-count")).toHaveTextContent(
      String(ARTIFACT_OPTIONS.length)
    );
  });

  it("updating one global fact does not change other global facts; section drafts stay separate", async () => {
    const user = userEvent.setup();
    server.use(http.post("/api/parse-charter", async () => HttpResponse.json(SAMPLE_PARSE)));
    await uploadAndContinue(user);
    await screen.findByTestId("fact-edit-project_name");
    const desc = screen.getByTestId("fact-display-project_description");
    expect(desc).toHaveTextContent("Scope line one.");
    await user.clear(screen.getByTestId("fact-edit-project_name"));
    await user.type(screen.getByTestId("fact-edit-project_name"), "Edited Name");
    expect(screen.getByTestId("fact-display-project_name")).toHaveTextContent("Edited Name");
    expect(desc).toHaveTextContent("Scope line one.");

    await user.type(screen.getByTestId("section-draft-title_slide"), "Draft title body");
    expect(screen.getByTestId("section-draft-title_slide")).toHaveValue("Draft title body");
    expect(screen.getByTestId("fact-display-project_name")).toHaveTextContent("Edited Name");
  });
});
