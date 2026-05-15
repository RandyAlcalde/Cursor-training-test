# Integrations still needed (POC)

The current codebase runs locally without external API keys for the main UI flow:

- **Charter parse** and **ZIP export** use the local FastAPI app.
- **Workspace AI** uses an in-browser deterministic client (`defaultWorkspaceAiClient`); no LLM API is wired yet (see BACKLOG F-05).

Optional / future:

- **Real LLM provider** — credentials and adapter when F-05 connects a live provider.
- **Official branded templates** — replace bootstrap-generated `fixtures/output/*.xlsx` and `kickoff_deck_template.pptx` with your real files, or set `CHARTER_POC_TIMELINE_TEMPLATE` and `CHARTER_POC_KICKOFF_TEMPLATE` to their paths (see `.env.example`).

Nothing else (OAuth, email, object storage, etc.) is required for the current POC scope.
