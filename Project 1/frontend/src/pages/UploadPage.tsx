import { Link } from "react-router-dom";

import { ARTIFACT_OPTIONS } from "../config/artifacts";
import { useWorkflow } from "../context/WorkflowContext";

export function UploadPage() {
  const {
    charterFile,
    fileValidationError,
    setCharterFromInput,
    selectedArtifactIds,
    toggleArtifact,
    selectAllArtifacts,
  } = useWorkflow();

  return (
    <main className="page">
      <div className="page-inner">
        <header className="page-header">
          <h1>Charter upload</h1>
          <p className="lede">
            Upload the official Project Charter workbook and choose which documents you want to
            include in this session.
          </p>
        </header>

        <section className="panel" aria-labelledby="upload-heading">
          <h2 id="upload-heading" className="panel-title">
            Charter workbook
          </h2>
          <div className="field">
            <label className="file-label" htmlFor="charter-upload">
              Upload Project Charter (.xlsx)
            </label>
            <input
              id="charter-upload"
              className="file-input"
              type="file"
              accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
              onChange={(e) => {
                const f = e.target.files?.[0] ?? null;
                setCharterFromInput(f);
              }}
            />
            {charterFile ? (
              <p className="file-ok" data-testid="charter-file-name">
                Selected: <strong>{charterFile.name}</strong>
              </p>
            ) : null}
            {fileValidationError ? (
              <div className="field-error" role="alert">
                {fileValidationError}
              </div>
            ) : null}
          </div>
        </section>

        <section className="panel" aria-labelledby="outputs-heading">
          <div className="panel-head">
            <h2 id="outputs-heading" className="panel-title">
              Output documents
            </h2>
            <button type="button" className="btn secondary" onClick={selectAllArtifacts}>
              Select all
            </button>
          </div>
          <ul className="artifact-list" role="list" aria-label="Output documents">
            {ARTIFACT_OPTIONS.map((opt) => {
              const id = opt.id;
              const checked = selectedArtifactIds.has(id);
              const inputId = `artifact-${opt.id}`;
              return (
                <li
                  key={opt.id}
                  className={`artifact-row ${opt.activeInPoc ? "artifact-row--poc" : "artifact-row--non-poc"}`}
                  data-testid={`artifact-row-${opt.id}`}
                  data-poc-active={opt.activeInPoc ? "true" : "false"}
                >
                  <div className="artifact-main">
                    <input
                      id={inputId}
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleArtifact(id)}
                    />
                    <label htmlFor={inputId} className="artifact-label">
                      {opt.label}
                    </label>
                  </div>
                  <div className="artifact-meta" aria-hidden={false}>
                    {opt.activeInPoc ? (
                      <span className="badge badge--poc">Included in this POC</span>
                    ) : (
                      <span className="badge badge--non-poc">Not generated in this POC</span>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>

        <footer className="page-footer">
          <Link className="btn primary" to="/preview">
            Continue workflow
          </Link>
        </footer>
      </div>
    </main>
  );
}
