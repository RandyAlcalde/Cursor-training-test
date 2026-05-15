import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";

import { postExportPackage } from "../api/exportPackage";
import { ARTIFACT_OPTIONS } from "../config/artifacts";
import { REVIEW_SECTIONS, type ReviewSectionId } from "../config/reviewSections";
import { useReviewWorkspace } from "../context/ReviewWorkspaceContext";
import { useSession } from "../context/SessionContext";
import { useWorkflow } from "../context/WorkflowContext";
import type { ResultsLocationState } from "../types/resultsExport";

export function WorkspacePage() {
  const navigate = useNavigate();
  const { charterFile, selectedArtifactIds } = useWorkflow();
  const { sessionId, sessionIdError, effectiveSourceFacts, confidence, assumptions } = useSession();
  const {
    activeSectionId,
    setActiveSectionId,
    reviewBodies,
    setReviewBody,
    approvals,
    approveSection,
    chatMessages,
    sendUserMessage,
    regenerateActiveSection,
    workspaceStatus,
    workspaceError,
    canExportPoc,
    blockingSectionIds,
  } = useReviewWorkspace();

  const [draft, setDraft] = useState("");
  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);

  const selectedLabels = ARTIFACT_OPTIONS.filter((a) => selectedArtifactIds.has(a.id));

  const onSubmitChat = async (e: FormEvent) => {
    e.preventDefault();
    const t = draft;
    setDraft("");
    await sendUserMessage(t);
  };

  const onExportPackage = async () => {
    if (!sessionId || !effectiveSourceFacts) return;
    setExportError(null);
    setExporting(true);
    try {
      const parsed = await postExportPackage({
        session_id: sessionId,
        selected_artifact_ids: [...selectedArtifactIds],
        source_facts: effectiveSourceFacts,
        section_overrides: { ...reviewBodies },
        timeline_rows: [],
        approvals: { ...approvals },
        metrics: {
          overall_confidence_percent: confidence.overall_percent,
          assumption_count: assumptions.length,
        },
      });
      const downloadUrl = URL.createObjectURL(parsed.blob);
      navigate("/results", {
        state: {
          downloadUrl,
          generatedFiles: parsed.generatedFiles,
          excludedArtifactIds: parsed.excludedArtifactIds,
          confidencePercent: parsed.confidencePercent,
          assumptionCount: parsed.assumptionCount,
        } satisfies ResultsLocationState,
      });
    } catch (err) {
      setExportError(err instanceof Error ? err.message : "Export failed");
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="workspace-page">
      <aside className="workspace-left" data-testid="workspace-left" aria-label="Session summary">
        <div className="workspace-left-inner">
          <h1 className="workspace-brand">Review workspace</h1>
          <p className="muted workspace-sub">
            Left column stays fixed while you work through questions and drafts.
          </p>

          <section className="panel workspace-frozen">
            <h2 className="panel-title">Charter</h2>
            <p className="workspace-file" data-testid="workspace-charter-name">
              {charterFile ? charterFile.name : "No file (return to upload)"}
            </p>
          </section>

          <section className="panel workspace-frozen">
            <h2 className="panel-title">Selected outputs</h2>
            {selectedLabels.length === 0 ? (
              <p className="muted">None selected</p>
            ) : (
              <ul className="workspace-selected-list">
                {selectedLabels.map((a) => (
                  <li key={a.id}>
                    {a.label}
                    {!a.activeInPoc ? (
                      <span className="badge badge--non-poc workspace-mini-badge">Not in POC export</span>
                    ) : null}
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="panel workspace-frozen">
            <h2 className="panel-title">Export readiness (POC)</h2>
            <p className="muted">
              Export stays gated until every required section for selected POC outputs is approved.
              Non-POC selections do not add requirements.
            </p>
            <p
              className={canExportPoc ? "export-gate export-gate--ready" : "export-gate export-gate--blocked"}
              data-testid="export-gate-status"
            >
              {canExportPoc ? "Ready for export" : `Blocked — ${blockingSectionIds.length} section(s)`}
            </p>
            {sessionIdError ? (
              <p className="field-error" role="alert" data-testid="session-id-error">
                Session: {sessionIdError}
              </p>
            ) : null}
            {exportError ? (
              <p className="field-error" role="alert" data-testid="export-package-error">
                {exportError}
              </p>
            ) : null}
            <button
              type="button"
              className="btn primary"
              data-testid="export-package-button"
              disabled={
                !canExportPoc ||
                !sessionId ||
                !effectiveSourceFacts ||
                exporting ||
                Boolean(sessionIdError)
              }
              onClick={() => void onExportPackage()}
            >
              {exporting ? "Packaging…" : "Download POC package"}
            </button>
          </section>

          <nav className="workspace-nav">
            <Link to="/preview">← Parse preview</Link>
            <Link to="/">Upload</Link>
          </nav>
        </div>
      </aside>

      <section className="workspace-right" aria-label="Chat and review">
        <div className="workspace-right-inner">
          <header className="workspace-right-head">
            <label className="workspace-section-label" htmlFor="section-select">
              Review section
            </label>
            <select
              id="section-select"
              className="workspace-select"
              value={activeSectionId}
              onChange={(e) => setActiveSectionId(e.target.value as ReviewSectionId)}
            >
              {REVIEW_SECTIONS.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.label}
                </option>
              ))}
            </select>
            <span
              className="workspace-approval-pill"
              data-testid={`section-approval-${activeSectionId}`}
              data-approved={approvals[activeSectionId] === "approved" ? "true" : "false"}
            >
              {approvals[activeSectionId] === "approved" ? "Approved" : "Pending"}
            </span>
          </header>

          <div className="workspace-editor-block">
            <label className="stack" htmlFor="section-body">
              Suggested content (edit in place)
              <textarea
                id="section-body"
                data-testid="workspace-section-body"
                className="draft-area workspace-body"
                rows={8}
                value={reviewBodies[activeSectionId] ?? ""}
                onChange={(e) => setReviewBody(activeSectionId, e.target.value)}
              />
            </label>
            <div className="workspace-actions">
              <button
                type="button"
                className="btn secondary"
                data-testid={`regenerate-section-${activeSectionId}`}
                onClick={() => void regenerateActiveSection()}
                disabled={workspaceStatus === "loading"}
              >
                Regenerate this section only
              </button>
              <button
                type="button"
                className="btn primary"
                data-testid={`approve-section-${activeSectionId}`}
                onClick={() => approveSection(activeSectionId)}
                disabled={approvals[activeSectionId] === "approved"}
              >
                Approve section
              </button>
            </div>
          </div>

          <div className="workspace-chat" data-testid="workspace-chat">
            <h2 className="panel-title">AI questions &amp; answers</h2>

            <p data-testid="workspace-status" data-value={workspaceStatus} className="workspace-status-line">
              Status: <strong>{workspaceStatus}</strong>
            </p>

            {workspaceStatus === "loading" ? (
              <p role="status" data-testid="workspace-loading">
                Working…
              </p>
            ) : null}

            {workspaceStatus === "error" && workspaceError ? (
              <div className="field-error" role="alert" data-testid="workspace-error">
                {workspaceError}
              </div>
            ) : null}

            {workspaceStatus === "success" ? (
              <p className="workspace-success" data-testid="workspace-success">
                Updated.
              </p>
            ) : null}

            {chatMessages.length === 0 && workspaceStatus === "idle" ? (
              <p className="muted" data-testid="workspace-empty">
                Ask a question or request a refinement. Assistant output appears here.
              </p>
            ) : null}

            <ul className="workspace-chat-log" aria-live="polite">
              {chatMessages.map((m) => (
                <li
                  key={m.id}
                  className={m.role === "user" ? "chat-bubble chat-bubble--user" : "chat-bubble chat-bubble--assistant"}
                  data-testid={`chat-message-${m.role}`}
                >
                  <span className="chat-role">{m.role === "user" ? "You" : "Assistant"}</span>
                  <pre className="chat-body">{m.content}</pre>
                </li>
              ))}
            </ul>

            <form className="workspace-chat-form" onSubmit={(e) => void onSubmitChat(e)}>
              <label className="sr-only" htmlFor="workspace-chat-input">
                Message
              </label>
              <input
                id="workspace-chat-input"
                data-testid="workspace-chat-input"
                className="workspace-chat-input"
                type="text"
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                placeholder="Type an answer or instruction…"
                disabled={workspaceStatus === "loading"}
              />
              <button type="submit" className="btn primary" disabled={workspaceStatus === "loading"}>
                Send
              </button>
            </form>
          </div>
        </div>
      </section>
    </div>
  );
}
