import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { SessionProvider } from "../context/SessionContext";
import { WorkflowProvider } from "../context/WorkflowContext";
import { ARTIFACT_OPTIONS } from "../config/artifacts";
import { PreviewPage } from "./PreviewPage";
import { UploadPage } from "./UploadPage";

const XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

function renderUpload(initialPath = "/") {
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

describe("UploadPage", () => {
  it("accepts a valid .xlsx upload", async () => {
    const user = userEvent.setup();
    renderUpload();
    const input = screen.getByLabelText(/upload project charter/i) as HTMLInputElement;
    const file = new File(["PK"], "charter.xlsx", { type: XLSX_TYPE });
    await user.upload(input, file);
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    expect(screen.getByTestId("charter-file-name")).toHaveTextContent("charter.xlsx");
  });

  it("rejects invalid file type with a visible error", async () => {
    const user = userEvent.setup();
    renderUpload();
    const input = screen.getByLabelText(/upload project charter/i);
    const file = new File(["%PDF"], "report.pdf", { type: "application/pdf" });
    await user.upload(input, file);
    const alert = await screen.findByRole("alert");
    expect(alert).toBeVisible();
    expect(alert.textContent).toMatch(/\.xlsx|spreadsheet|not supported/i);
  });

  it("Select all checks every artifact option", async () => {
    const user = userEvent.setup();
    renderUpload();
    await user.click(screen.getByRole("button", { name: /select all/i }));
    const list = screen.getByRole("list", { name: /output documents/i });
    const checkboxes = within(list).getAllByRole("checkbox");
    expect(checkboxes).toHaveLength(ARTIFACT_OPTIONS.length);
    for (const cb of checkboxes) {
      expect(cb).toBeChecked();
    }
  });

  it("allows selecting non-POC options", async () => {
    const user = userEvent.setup();
    renderUpload();
    const raci = screen.getByRole("checkbox", { name: /raci workbook/i });
    expect(raci).not.toBeChecked();
    await user.click(raci);
    expect(raci).toBeChecked();
  });

  it("visually distinguishes active POC outputs from non-POC outputs", () => {
    renderUpload();
    const kickoff = screen.getByTestId("artifact-row-kickoff-deck");
    const raci = screen.getByTestId("artifact-row-raci-workbook");
    expect(kickoff).toHaveAttribute("data-poc-active", "true");
    expect(raci).toHaveAttribute("data-poc-active", "false");
    expect(within(kickoff).getByText(/included in this poc/i)).toBeInTheDocument();
    expect(within(raci).getByText(/not generated in this poc/i)).toBeInTheDocument();
  });

  it("persists charter file and selections while navigating within the workflow", async () => {
    const user = userEvent.setup();
    renderUpload("/");
    const input = screen.getByLabelText(/upload project charter/i);
    await user.upload(input, new File(["PK"], "keep.xlsx", { type: XLSX_TYPE }));
    await user.click(screen.getByRole("button", { name: /select all/i }));
    await user.click(screen.getByRole("link", { name: /continue workflow/i }));
    expect(await screen.findByTestId("preview-charter-name")).toHaveTextContent("keep.xlsx");
    expect(screen.getByTestId("preview-selected-count")).toHaveTextContent(
      String(ARTIFACT_OPTIONS.length)
    );
  });
});
