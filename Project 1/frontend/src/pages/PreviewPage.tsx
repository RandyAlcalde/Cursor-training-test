import { useEffect } from "react";
import { Link } from "react-router-dom";

import { SOURCE_FACT_FIELDS } from "../config/sourceFactFields";
import { useSession } from "../context/SessionContext";
import { useWorkflow } from "../context/WorkflowContext";

function formatFactValue(value: string | null | undefined): string {
  if (value == null || value === "") {
    return "—";
  }
  return value;
}

export function PreviewPage() {
  const { charterFile, selectedArtifactIds } = useWorkflow();
  const {
    parseResult,
    parseLoading,
    parseError,
    loadParse,
    effectiveSourceFacts,
    setUserFactEdit,
    sectionDrafts,
    setSectionDraft,
  } = useSession();

  useEffect(() => {
    if (!charterFile) return;
    void loadParse(charterFile);
  }, [charterFile, loadParse]);

  if (!charterFile) {
    return (
      <main className="page">
        <div className="page-inner">
          <h1>Parse preview</h1>
          <p>Upload a charter workbook first.</p>
          <Link to="/">Back to upload</Link>
        </div>
      </main>
    );
  }

  return (
    <main className="page">
      <div className="page-inner">
        <header className="page-header">
          <h1>Parse preview</h1>
          <p className="lede">
            Review what was read from the charter before any AI-assisted steps. Blank template
            cells are listed as gaps, not as file errors.
          </p>
          <p data-testid="preview-charter-name">
            <strong>Charter:</strong> {charterFile.name}
          </p>
          <p data-testid="preview-selected-count">
            <strong>Selected outputs:</strong> {selectedArtifactIds.size}
          </p>
          <p className="sr-only" data-testid="session-parse-project_name">
            {effectiveSourceFacts?.project_name ?? ""}
          </p>
          <p className="sr-only" data-testid="session-selected-artifact-count">
            {selectedArtifactIds.size}
          </p>
        </header>

        {parseLoading ? <p role="status">Parsing workbook…</p> : null}

        {parseError ? (
          <div className="field-error" role="alert" data-testid="parse-structural-error">
            {parseError}
          </div>
        ) : null}

        {!parseLoading && !parseError && parseResult ? (
          <>
            {parseResult.warnings.length > 0 ? (
              <section
                className="panel panel--warnings"
                aria-label="Parse warnings"
                role="region"
              >
                <h2 className="panel-title">Parse warnings</h2>
                <ul className="warning-list">
                  {parseResult.warnings.map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              </section>
            ) : null}

            <section className="panel" aria-labelledby="gaps-heading">
              <h2 id="gaps-heading" className="panel-title">
                Missing fields (gaps)
              </h2>
              <p className="muted">
                These charter fields were empty or could not be read — they are not structural
                errors.
              </p>
              <ul data-testid="missing-fields" className="missing-list">
                {parseResult.missing_field_ids.map((id) => (
                  <li key={id}>{id.replaceAll("_", " ")}</li>
                ))}
              </ul>
            </section>

            <section className="panel" aria-labelledby="facts-heading">
              <h2 id="facts-heading" className="panel-title">
                Extracted source facts (global charter)
              </h2>
              <p className="muted">
                Values come from the workbook parse; you can adjust global facts here. Kickoff
                section drafts are kept separate below.
              </p>
              <div className="facts-grid">
                {SOURCE_FACT_FIELDS.map(({ id, label }) => {
                  const display = formatFactValue(effectiveSourceFacts?.[id] ?? null);
                  const isName = id === "project_name";
                  return (
                    <div key={id} className="fact-row">
                      <div className="fact-label">{label}</div>
                      <div className="fact-value" data-testid={`fact-display-${id}`}>
                        {display}
                      </div>
                      {isName ? (
                        <input
                          className="fact-input"
                          type="text"
                          aria-label="Edit project name"
                          data-testid="fact-edit-project_name"
                          value={effectiveSourceFacts?.project_name ?? ""}
                          onChange={(e) => setUserFactEdit("project_name", e.target.value)}
                        />
                      ) : null}
                    </div>
                  );
                })}
              </div>
            </section>

            <section className="panel" aria-labelledby="sections-heading">
              <h2 id="sections-heading" className="panel-title">
                Section-bound content (session)
              </h2>
              <p className="muted">
                Draft text for deck sections stays separate from charter source facts.
              </p>
              <label className="stack" htmlFor="draft-title_slide">
                Title slide draft
                <textarea
                  id="draft-title_slide"
                  data-testid="section-draft-title_slide"
                  className="draft-area"
                  rows={3}
                  value={sectionDrafts.title_slide ?? ""}
                  onChange={(e) => setSectionDraft("title_slide", e.target.value)}
                />
              </label>
            </section>
          </>
        ) : null}

        <footer className="page-footer page-footer--split">
          <Link className="btn primary" to="/workspace">
            Continue to review workspace
          </Link>
          <Link to="/">Back to upload</Link>
        </footer>
      </div>
    </main>
  );
}
