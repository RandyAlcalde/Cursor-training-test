import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import { App } from "./App";
import "./index.css";

/** Match Vite `base` (`/` dev, `/app/` when built with `--mode embed`). */
function routerBasename(): string | undefined {
  const raw = import.meta.env.BASE_URL;
  if (!raw || raw === "/") return undefined;
  return raw.endsWith("/") ? raw.slice(0, -1) : raw;
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter basename={routerBasename()}>
      <App />
    </BrowserRouter>
  </StrictMode>
);
