import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";

import type { ArtifactId } from "../config/artifacts";
import { REVIEW_SECTIONS } from "../config/reviewSections";
import { ReviewWorkspaceProvider } from "../context/ReviewWorkspaceContext";
import { SessionProvider } from "../context/SessionContext";
import { WorkflowProvider } from "../context/WorkflowContext";
import type { WorkspaceAiClient } from "../lib/workspaceAi";
import { defaultWorkspaceAiClient } from "../lib/workspaceAi";
import { SAMPLE_PARSE } from "../test/parseFixtures";
import { ResultsPage } from "./ResultsPage";
import { WorkspacePage } from "./WorkspacePage";

const XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet";

function renderWorkspace(options?: {
  ai?: WorkspaceAiClient;
  initialSelected?: readonly ArtifactId[];
  file?: File | null;
}) {
  return render(
    <MemoryRouter initialEntries={["/workspace"]}>
      <WorkflowProvider
        initialSelectedArtifactIds={options?.initialSelected}
        initialCharterFile={options?.file ?? new File(["PK"], "charter.xlsx", { type: XLSX })}
      >
        <SessionProvider initialParseResult={SAMPLE_PARSE}>
          <ReviewWorkspaceProvider aiClient={options?.ai ?? defaultWorkspaceAiClient}>
            <Routes>
              <Route path="/workspace" element={<WorkspacePage />} />
              <Route path="/results" element={<ResultsPage />} />
            </Routes>
          </ReviewWorkspaceProvider>
        </SessionProvider>
      </WorkflowProvider>
    </MemoryRouter>
  );
}

describe("WorkspacePage", () => {
  it("keeps the left summary visible while using chat", async () => {
    const user = userEvent.setup();
    renderWorkspace({
      initialSelected: ["kickoff-deck"],
    });
    expect(screen.getByTestId("workspace-left")).toBeVisible();
    await user.type(screen.getByTestId("workspace-chat-input"), "Hello");
    await user.click(screen.getByRole("button", { name: /send/i }));
    expect(screen.getByTestId("workspace-left")).toBeVisible();
  });

  it("sends chat input and renders assistant output", async () => {
    const user = userEvent.setup();
    renderWorkspace({ initialSelected: ["kickoff-deck"] });
    await user.type(screen.getByTestId("workspace-chat-input"), "Clarify scope");
    await user.click(screen.getByRole("button", { name: /send/i }));
    expect(await screen.findByText(/Questions/i)).toBeInTheDocument();
    const assistants = screen.getAllByTestId("chat-message-assistant");
    expect(assistants.length).toBeGreaterThan(0);
  });

  it("approving one section does not approve others", async () => {
    const user = userEvent.setup();
    renderWorkspace({ initialSelected: ["kickoff-deck"] });
    await user.click(screen.getByTestId("approve-section-kickoff_overview"));
    expect(screen.getByTestId("section-approval-kickoff_overview")).toHaveAttribute(
      "data-approved",
      "true"
    );
    await user.selectOptions(screen.getByLabelText(/review section/i), "kickoff_schedule");
    expect(screen.getByTestId("section-approval-kickoff_schedule")).toHaveAttribute(
      "data-approved",
      "false"
    );
  });

  it("regenerating one section preserves manual edits in another section", async () => {
    const user = userEvent.setup();
    const ai: WorkspaceAiClient = {
      chatTurn: async ({ bodies, sectionId }) => ({
        assistantMessage: "ok",
        suggestedBodyPatch: bodies[sectionId],
      }),
      regenerate: async ({ sectionId }) => ({
        suggestedBody: `[R]${sectionId}`,
      }),
    };
    renderWorkspace({ ai, initialSelected: ["kickoff-deck"] });

    await user.selectOptions(screen.getByLabelText(/review section/i), "kickoff_schedule");
    await user.clear(screen.getByTestId("workspace-section-body"));
    await user.type(screen.getByTestId("workspace-section-body"), "B-manual-text");

    await user.selectOptions(screen.getByLabelText(/review section/i), "kickoff_overview");
    await user.click(screen.getByTestId("regenerate-section-kickoff_overview"));

    await user.selectOptions(screen.getByLabelText(/review section/i), "kickoff_schedule");
    expect(screen.getByTestId("workspace-section-body")).toHaveValue("B-manual-text");
  });

  it("shows export ready when only non-POC artifacts are selected", () => {
    renderWorkspace({
      initialSelected: ["raci-workbook"],
      file: new File(["PK"], "c.xlsx", { type: XLSX }),
    });
    expect(screen.getByTestId("export-gate-status")).toHaveTextContent(/Ready/i);
  });

  it("shows loading, error, success, and empty states", async () => {
    const user = userEvent.setup();
    let resolveChat!: (v: { assistantMessage: string }) => void;
    const chatPromise = new Promise<{ assistantMessage: string }>((res) => {
      resolveChat = res;
    });

    const aiFail: WorkspaceAiClient = {
      chatTurn: async () => {
        throw new Error("network-down");
      },
      regenerate: async () => ({ suggestedBody: "x" }),
    };

    const { unmount } = renderWorkspace({
      ai: {
        chatTurn: () => chatPromise as Promise<{ assistantMessage: string }>,
        regenerate: async () => ({ suggestedBody: "x" }),
      },
      initialSelected: ["kickoff-deck"],
    });

    expect(screen.getByTestId("workspace-empty")).toBeInTheDocument();
    expect(screen.getByTestId("workspace-status")).toHaveAttribute("data-value", "idle");

    await user.type(screen.getByTestId("workspace-chat-input"), "wait");
    await user.click(screen.getByRole("button", { name: /send/i }));
    expect(screen.getByTestId("workspace-status")).toHaveAttribute("data-value", "loading");
    expect(screen.getByTestId("workspace-loading")).toBeInTheDocument();

    resolveChat!({ assistantMessage: "Done." });
    expect(await screen.findByTestId("workspace-status")).toHaveAttribute("data-value", "success");
    expect(screen.getByTestId("workspace-success")).toBeInTheDocument();

    unmount();

    renderWorkspace({ ai: aiFail, initialSelected: ["kickoff-deck"] });
    await user.type(screen.getByTestId("workspace-chat-input"), "x");
    await user.click(screen.getByRole("button", { name: /send/i }));
    expect(await screen.findByTestId("workspace-error")).toHaveTextContent(/network-down/i);
    expect(screen.getByTestId("workspace-status")).toHaveAttribute("data-value", "error");
  });

  it("navigates to results after export with excluded non-POC artifacts listed", async () => {
    const user = userEvent.setup();
    renderWorkspace({
      initialSelected: ["kickoff-deck", "ms-project-export"],
    });
    for (const s of REVIEW_SECTIONS.filter((x) => x.artifact === "kickoff")) {
      await user.selectOptions(screen.getByLabelText(/review section/i), s.id);
      await user.click(screen.getByTestId(`approve-section-${s.id}`));
    }
    await waitFor(() => expect(screen.getByTestId("export-package-button")).not.toBeDisabled());
    await user.click(screen.getByTestId("export-package-button"));
    expect(await screen.findByTestId("results-page")).toBeInTheDocument();
    expect(screen.getByTestId("results-excluded-list")).toHaveTextContent(/MS Project/i);
    expect(screen.getByTestId("results-confidence")).toHaveTextContent(/82/);
    expect(screen.getByTestId("results-assumptions")).toHaveTextContent("2");
  });
});
