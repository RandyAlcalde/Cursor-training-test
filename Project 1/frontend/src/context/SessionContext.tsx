import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type Dispatch,
  type ReactNode,
  type SetStateAction,
} from "react";

import { parseCharterWorkbook, ParseCharterHttpError } from "../api/parseCharter";
import type { CharterParseResponse, SourceFactsJson } from "../types/charterParse";

export type ApprovalStatus = "pending" | "approved" | "rejected";

export type AssumptionRecord = {
  id: string;
  statement: string;
  linked_section_id?: string | null;
};

export type ConfidenceState = {
  overall_percent: number;
  by_section: Record<string, number>;
};

function mergeEffectiveFacts(
  base: SourceFactsJson | null,
  edits: Record<string, string>
): SourceFactsJson | null {
  if (!base) return null;
  const out: SourceFactsJson = { ...base };
  for (const [k, v] of Object.entries(edits)) {
    (out as Record<string, string | null>)[k] = v === "" ? null : v;
  }
  return out;
}

export type SessionContextValue = {
  /** Server-side transient session for export packaging (F-11). */
  sessionId: string | null;
  sessionIdError: string | null;
  /** Latest successful parse from the server (immutable baseline for this load). */
  parseResult: CharterParseResponse | null;
  parseLoading: boolean;
  /** Structural / transport errors only — blank cells are not errors. */
  parseError: string | null;
  loadParse: (file: File) => Promise<void>;
  /** User overrides to global charter facts only (by field id). */
  userFactEdits: Record<string, string>;
  setUserFactEdit: (fieldId: string, value: string) => void;
  effectiveSourceFacts: SourceFactsJson | null;
  assumptions: AssumptionRecord[];
  setAssumptions: Dispatch<SetStateAction<AssumptionRecord[]>>;
  confidence: ConfidenceState;
  setConfidence: Dispatch<SetStateAction<ConfidenceState>>;
  approvalBySection: Record<string, ApprovalStatus>;
  setApprovalForSection: (sectionId: string, status: ApprovalStatus) => void;
  /** Kickoff (and similar) section-bound drafts — separate from global charter facts. */
  sectionDrafts: Record<string, string>;
  setSectionDraft: (sectionId: string, value: string) => void;
};

const SessionContext = createContext<SessionContextValue | null>(null);

export type SessionProviderProps = {
  children: ReactNode;
  /** Tests / stories: skip preview and seed parse + facts. */
  initialParseResult?: CharterParseResponse | null;
};

export function SessionProvider({
  children,
  initialParseResult = null,
}: SessionProviderProps) {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sessionIdError, setSessionIdError] = useState<string | null>(null);
  const [parseResult, setParseResult] = useState<CharterParseResponse | null>(() => initialParseResult);
  const [parseLoading, setParseLoading] = useState(false);
  const [parseError, setParseError] = useState<string | null>(null);
  const [userFactEdits, setUserFactEdits] = useState<Record<string, string>>({});
  const [assumptions, setAssumptions] = useState<AssumptionRecord[]>([]);
  const [confidence, setConfidence] = useState<ConfidenceState>({
    overall_percent: 0,
    by_section: {},
  });
  const [approvalBySection, setApprovalBySection] = useState<
    Record<string, ApprovalStatus>
  >({});
  const [sectionDrafts, setSectionDrafts] = useState<Record<string, string>>({});

  useEffect(() => {
    let cancelled = false;
    void fetch("/api/sessions", { method: "POST" })
      .then(async (r) => {
        if (!r.ok) throw new Error(`Session HTTP ${r.status}`);
        return r.json() as Promise<{ session_id: string }>;
      })
      .then((j) => {
        if (!cancelled) {
          setSessionId(j.session_id);
          setSessionIdError(null);
        }
      })
      .catch((e: unknown) => {
        if (!cancelled) {
          setSessionId(null);
          setSessionIdError(e instanceof Error ? e.message : "Session init failed");
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const loadParse = useCallback(async (file: File) => {
    setParseLoading(true);
    setParseError(null);
    try {
      const res = await parseCharterWorkbook(file);
      setParseResult(res);
      setUserFactEdits({});
      setSectionDrafts({});
    } catch (e) {
      setParseResult(null);
      if (e instanceof ParseCharterHttpError) {
        setParseError(e.message);
      } else {
        setParseError(e instanceof Error ? e.message : "Parse failed");
      }
    } finally {
      setParseLoading(false);
    }
  }, []);

  const setUserFactEdit = useCallback((fieldId: string, value: string) => {
    setUserFactEdits((prev) => ({ ...prev, [fieldId]: value }));
  }, []);

  const setSectionDraft = useCallback((sectionId: string, value: string) => {
    setSectionDrafts((prev) => ({ ...prev, [sectionId]: value }));
  }, []);

  const setApprovalForSection = useCallback((sectionId: string, status: ApprovalStatus) => {
    setApprovalBySection((prev) => ({ ...prev, [sectionId]: status }));
  }, []);

  const effectiveSourceFacts = useMemo(
    () => mergeEffectiveFacts(parseResult?.source_facts ?? null, userFactEdits),
    [parseResult, userFactEdits]
  );

  const value = useMemo<SessionContextValue>(
    () => ({
      sessionId,
      sessionIdError,
      parseResult,
      parseLoading,
      parseError,
      loadParse,
      userFactEdits,
      setUserFactEdit,
      effectiveSourceFacts,
      assumptions,
      setAssumptions,
      confidence,
      setConfidence,
      approvalBySection,
      setApprovalForSection,
      sectionDrafts,
      setSectionDraft,
    }),
    [
      approvalBySection,
      assumptions,
      confidence,
      effectiveSourceFacts,
      loadParse,
      parseError,
      parseLoading,
      parseResult,
      sectionDrafts,
      sessionId,
      sessionIdError,
      setApprovalForSection,
      setSectionDraft,
      setUserFactEdit,
      userFactEdits,
    ]
  );

  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): SessionContextValue {
  const ctx = useContext(SessionContext);
  if (!ctx) {
    throw new Error("useSession must be used within SessionProvider");
  }
  return ctx;
}
