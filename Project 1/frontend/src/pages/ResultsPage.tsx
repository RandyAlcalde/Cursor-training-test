import { useEffect } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { ARTIFACT_OPTIONS } from "../config/artifacts";
import type { ResultsLocationState } from "../types/resultsExport";

function labelForArtifactId(id: string): string {
  return ARTIFACT_OPTIONS.find((a) => a.id === id)?.label ?? id;
}

export function ResultsPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as ResultsLocationState | null;

  useEffect(() => {
    return () => {
      if (state?.downloadUrl) {
        URL.revokeObjectURL(state.downloadUrl);
      }
    };
  }, [state?.downloadUrl]);

  if (!state?.downloadUrl) {
    return (
      <main className="page">
        <div className="page-inner">
          <h1>Results</h1>
          <p className="muted">No export payload. Complete the review workspace export first.</p>
          <Link to="/workspace">Back to workspace</Link>
        </div>
      </main>
    );
  }

  return (
    <main className="page" data-testid="results-page">
      <div className="page-inner">
        <header className="page-header">
          <h1>Export results</h1>
          <p className="lede">
            Packaged outputs are available for download during this browser session. Server-side
            transient files are removed after export per POC policy.
          </p>
        </header>

        <section className="panel" aria-labelledby="gen-heading">
          <h2 id="gen-heading" className="panel-title">
            Generated files (in ZIP)
          </h2>
          {state.generatedFiles.length === 0 ? (
            <p className="muted">None</p>
          ) : (
            <ul data-testid="results-generated-list">
              {state.generatedFiles.map((name) => (
                <li key={name}>{name}</li>
              ))}
            </ul>
          )}
          <p className="results-actions">
            <a
              className="btn primary"
              data-testid="results-download-zip"
              href={state.downloadUrl}
              download="charter_poc_outputs.zip"
            >
              Download ZIP
            </a>
          </p>
        </section>

        <section className="panel" aria-labelledby="excl-heading">
          <h2 id="excl-heading" className="panel-title">
            Selected but not in this ZIP
          </h2>
          <p className="muted">
            Non-POC artifacts stay visible in the checklist but are not generated in this proof of
            concept.
          </p>
          {state.excludedArtifactIds.length === 0 ? (
            <p className="muted" data-testid="results-excluded-empty">
              None
            </p>
          ) : (
            <ul data-testid="results-excluded-list">
              {state.excludedArtifactIds.map((id) => (
                <li key={id}>
                  {labelForArtifactId(id)}
                  <span className="badge badge--non-poc workspace-mini-badge">Not in POC export</span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel results-metrics" aria-labelledby="metrics-heading">
          <h2 id="metrics-heading" className="panel-title">
            Session metrics
          </h2>
          <dl className="results-dl" data-testid="results-metrics">
            <dt>Final confidence</dt>
            <dd data-testid="results-confidence">{state.confidencePercent}%</dd>
            <dt>Assumption count</dt>
            <dd data-testid="results-assumptions">{state.assumptionCount}</dd>
          </dl>
        </section>

        <nav className="page-nav">
          <button type="button" className="btn secondary" onClick={() => navigate("/workspace")}>
            Back to workspace
          </button>
          <Link to="/" className="btn secondary">
            Upload
          </Link>
        </nav>
      </div>
    </main>
  );
}
