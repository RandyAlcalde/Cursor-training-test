import { Route, Routes } from "react-router-dom";

import { ReviewWorkspaceProvider } from "./context/ReviewWorkspaceContext";
import { SessionProvider } from "./context/SessionContext";
import { WorkflowProvider } from "./context/WorkflowContext";
import { PreviewPage } from "./pages/PreviewPage";
import { ResultsPage } from "./pages/ResultsPage";
import { UploadPage } from "./pages/UploadPage";
import { WorkspacePage } from "./pages/WorkspacePage";

export function App() {
  return (
    <WorkflowProvider>
      <SessionProvider>
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/preview" element={<PreviewPage />} />
          <Route path="/results" element={<ResultsPage />} />
          <Route
            path="/workspace"
            element={
              <ReviewWorkspaceProvider>
                <WorkspacePage />
              </ReviewWorkspaceProvider>
            }
          />
        </Routes>
      </SessionProvider>
    </WorkflowProvider>
  );
}
