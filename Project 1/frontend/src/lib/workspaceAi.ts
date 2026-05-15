import type { ReviewSectionId } from "../config/reviewSections";

export type WorkspaceAiTurnInput = {
  sectionId: ReviewSectionId;
  userText: string;
  bodies: Readonly<Record<ReviewSectionId, string>>;
};

export type WorkspaceAiTurnResult = {
  assistantMessage: string;
  /** Optional refreshed suggested body for the active section only. */
  suggestedBodyPatch?: string;
};

export type WorkspaceAiRegenerateInput = {
  sectionId: ReviewSectionId;
  bodies: Readonly<Record<ReviewSectionId, string>>;
};

export type WorkspaceAiClient = {
  chatTurn(input: WorkspaceAiTurnInput): Promise<WorkspaceAiTurnResult>;
  regenerate(input: WorkspaceAiRegenerateInput): Promise<{ suggestedBody: string }>;
};

/** Deterministic stand-in until a real provider is wired (Feature 5 backend). */
export const defaultWorkspaceAiClient: WorkspaceAiClient = {
  async chatTurn(input) {
    const snippet = (input.bodies[input.sectionId] ?? "").slice(0, 80);
    return {
      assistantMessage: `**Questions**\n- Does this match the charter for section \`${input.sectionId}\`?\n\n**Suggestions**\n- Keep wording aligned with uploaded facts.\n\n_User said:_ ${input.userText}\n_Current draft:_ ${snippet || "_(empty)_"}`,
      suggestedBodyPatch: input.bodies[input.sectionId] ?? "",
    };
  },
  async regenerate(input) {
    const base = input.bodies[input.sectionId] ?? "";
    return {
      suggestedBody: base
        ? `[Regenerated] ${base}`
        : `[Regenerated draft for ${input.sectionId}]`,
    };
  },
};
