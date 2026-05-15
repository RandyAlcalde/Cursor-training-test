import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import {
  REVIEW_SECTIONS,
  blockingReviewSectionIds,
  canExportPocArtifacts,
  type ReviewSectionId,
} from "../config/reviewSections";
import { defaultWorkspaceAiClient, type WorkspaceAiClient } from "../lib/workspaceAi";
import { useWorkflow } from "./WorkflowContext";

export type WorkspaceChatMessage =
  | { id: string; role: "user"; content: string }
  | { id: string; role: "assistant"; content: string; sectionId?: ReviewSectionId };

export type WorkspacePanelStatus = "idle" | "loading" | "error" | "success";

function emptyBodies(): Record<ReviewSectionId, string> {
  const o = {} as Record<ReviewSectionId, string>;
  for (const s of REVIEW_SECTIONS) {
    o[s.id] = "";
  }
  return o;
}

function pendingApprovals(): Record<ReviewSectionId, "pending" | "approved"> {
  const o = {} as Record<ReviewSectionId, "pending" | "approved">;
  for (const s of REVIEW_SECTIONS) {
    o[s.id] = "pending";
  }
  return o;
}

export type ReviewWorkspaceContextValue = {
  activeSectionId: ReviewSectionId;
  setActiveSectionId: (id: ReviewSectionId) => void;
  reviewBodies: Record<ReviewSectionId, string>;
  setReviewBody: (id: ReviewSectionId, value: string) => void;
  approvals: Record<ReviewSectionId, "pending" | "approved">;
  approveSection: (id: ReviewSectionId) => void;
  chatMessages: WorkspaceChatMessage[];
  sendUserMessage: (text: string) => Promise<void>;
  regenerateActiveSection: () => Promise<void>;
  workspaceStatus: WorkspacePanelStatus;
  workspaceError: string | null;
  canExportPoc: boolean;
  blockingSectionIds: ReviewSectionId[];
  dismissSuccess: () => void;
};

const ReviewWorkspaceContext = createContext<ReviewWorkspaceContextValue | null>(null);

export type ReviewWorkspaceProviderProps = {
  children: ReactNode;
  aiClient?: WorkspaceAiClient;
};

export function ReviewWorkspaceProvider({
  children,
  aiClient = defaultWorkspaceAiClient,
}: ReviewWorkspaceProviderProps) {
  const { selectedArtifactIds } = useWorkflow();
  const [activeSectionId, setActiveSectionId] = useState<ReviewSectionId>(REVIEW_SECTIONS[0].id);
  const [reviewBodies, setReviewBodies] = useState<Record<ReviewSectionId, string>>(emptyBodies);
  const [approvals, setApprovals] =
    useState<Record<ReviewSectionId, "pending" | "approved">>(pendingApprovals);
  const [chatMessages, setChatMessages] = useState<WorkspaceChatMessage[]>([]);
  const [workspaceStatus, setWorkspaceStatus] = useState<WorkspacePanelStatus>("idle");
  const [workspaceError, setWorkspaceError] = useState<string | null>(null);

  const idRef = useRef(0);
  const nextId = () => {
    idRef.current += 1;
    return `ws-${idRef.current}`;
  };

  const bodiesRef = useRef(reviewBodies);
  useEffect(() => {
    bodiesRef.current = reviewBodies;
  }, [reviewBodies]);

  const canExportPoc = useMemo(
    () => canExportPocArtifacts(selectedArtifactIds, approvals),
    [approvals, selectedArtifactIds]
  );

  const blockingSectionIds = useMemo(
    () => blockingReviewSectionIds(selectedArtifactIds, approvals),
    [approvals, selectedArtifactIds]
  );

  const setReviewBody = useCallback((id: ReviewSectionId, value: string) => {
    setReviewBodies((prev) => ({ ...prev, [id]: value }));
  }, []);

  const approveSection = useCallback((id: ReviewSectionId) => {
    setApprovals((prev) => ({ ...prev, [id]: "approved" }));
  }, []);

  const dismissSuccess = useCallback(() => {
    setWorkspaceStatus("idle");
  }, []);

  const sendUserMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed) return;
      const tid = activeSectionId;
      setWorkspaceError(null);
      setWorkspaceStatus("loading");
      setChatMessages((m) => [...m, { id: nextId(), role: "user", content: trimmed }]);
      try {
        const res = await aiClient.chatTurn({
          sectionId: tid,
          userText: trimmed,
          bodies: bodiesRef.current,
        });
        setChatMessages((m) => [
          ...m,
          {
            id: nextId(),
            role: "assistant",
            content: res.assistantMessage,
            sectionId: tid,
          },
        ]);
        if (res.suggestedBodyPatch !== undefined) {
          setReviewBodies((prev) => ({ ...prev, [tid]: res.suggestedBodyPatch! }));
        }
        setWorkspaceStatus("success");
      } catch (e) {
        setWorkspaceError(e instanceof Error ? e.message : "Request failed");
        setWorkspaceStatus("error");
      }
    },
    [activeSectionId, aiClient]
  );

  const regenerateActiveSection = useCallback(async () => {
    const id = activeSectionId;
    setWorkspaceError(null);
    setWorkspaceStatus("loading");
    try {
      const { suggestedBody } = await aiClient.regenerate({
        sectionId: id,
        bodies: bodiesRef.current,
      });
      setReviewBodies((prev) => ({ ...prev, [id]: suggestedBody }));
      setChatMessages((m) => [
        ...m,
        {
          id: nextId(),
          role: "assistant",
          content: `Regenerated draft for **${id}**.`,
          sectionId: id,
        },
      ]);
      setWorkspaceStatus("success");
    } catch (e) {
      setWorkspaceError(e instanceof Error ? e.message : "Regeneration failed");
      setWorkspaceStatus("error");
    }
  }, [activeSectionId, aiClient]);

  const value = useMemo<ReviewWorkspaceContextValue>(
    () => ({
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
      dismissSuccess,
    }),
    [
      activeSectionId,
      approveSection,
      approvals,
      blockingSectionIds,
      canExportPoc,
      chatMessages,
      dismissSuccess,
      regenerateActiveSection,
      reviewBodies,
      sendUserMessage,
      setReviewBody,
      workspaceStatus,
      workspaceError,
    ]
  );

  return (
    <ReviewWorkspaceContext.Provider value={value}>{children}</ReviewWorkspaceContext.Provider>
  );
}

export function useReviewWorkspace(): ReviewWorkspaceContextValue {
  const ctx = useContext(ReviewWorkspaceContext);
  if (!ctx) {
    throw new Error("useReviewWorkspace must be used within ReviewWorkspaceProvider");
  }
  return ctx;
}
