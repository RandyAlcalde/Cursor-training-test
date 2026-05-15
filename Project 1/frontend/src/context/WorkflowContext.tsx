import {
  createContext,
  useCallback,
  useContext,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { ARTIFACT_OPTIONS, type ArtifactId } from "../config/artifacts";

export function validateCharterFile(file: File): string | null {
  const lower = file.name.toLowerCase();
  if (!lower.endsWith(".xlsx")) {
    return "Please upload an Excel workbook with a .xlsx extension.";
  }
  const type = file.type;
  if (!type) {
    return null;
  }
  const allowed =
    type === "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" ||
    type === "application/octet-stream";
  if (allowed) {
    return null;
  }
  if (type === "application/vnd.ms-excel.sheet.macroEnabled.12") {
    return "Macro-enabled workbooks are not supported. Use a standard .xlsx charter.";
  }
  return `This file type is not supported for charter upload (${type}). Use a .xlsx workbook.`;
}

type WorkflowContextValue = {
  charterFile: File | null;
  fileValidationError: string | null;
  setCharterFromInput: (file: File | null) => void;
  selectedArtifactIds: ReadonlySet<ArtifactId>;
  toggleArtifact: (id: ArtifactId) => void;
  selectAllArtifacts: () => void;
  selectedArtifactCount: number;
};

const WorkflowContext = createContext<WorkflowContextValue | null>(null);

export type WorkflowProviderProps = {
  children: ReactNode;
  /** Test / storybook: pre-select artifacts without visiting upload. */
  initialSelectedArtifactIds?: readonly ArtifactId[];
  initialCharterFile?: File | null;
};

export function WorkflowProvider({
  children,
  initialSelectedArtifactIds,
  initialCharterFile = null,
}: WorkflowProviderProps) {
  const [charterFile, setCharterFile] = useState<File | null>(() => initialCharterFile);
  const [fileValidationError, setFileValidationError] = useState<string | null>(null);
  const [selectedArtifactIds, setSelectedArtifactIds] = useState<Set<ArtifactId>>(() =>
    initialSelectedArtifactIds?.length
      ? new Set(initialSelectedArtifactIds)
      : new Set()
  );

  const setCharterFromInput = useCallback((file: File | null) => {
    if (!file) {
      setCharterFile(null);
      setFileValidationError(null);
      return;
    }
    const err = validateCharterFile(file);
    if (err) {
      setCharterFile(null);
      setFileValidationError(err);
      return;
    }
    setCharterFile(file);
    setFileValidationError(null);
  }, []);

  const toggleArtifact = useCallback((id: ArtifactId) => {
    setSelectedArtifactIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  }, []);

  const selectAllArtifacts = useCallback(() => {
    setSelectedArtifactIds(new Set(ARTIFACT_OPTIONS.map((a) => a.id)));
  }, []);

  const value = useMemo<WorkflowContextValue>(
    () => ({
      charterFile,
      fileValidationError,
      setCharterFromInput,
      selectedArtifactIds,
      toggleArtifact,
      selectAllArtifacts,
      selectedArtifactCount: selectedArtifactIds.size,
    }),
    [
      charterFile,
      fileValidationError,
      selectAllArtifacts,
      selectedArtifactIds,
      setCharterFromInput,
      toggleArtifact,
    ]
  );

  return (
    <WorkflowContext.Provider value={value}>{children}</WorkflowContext.Provider>
  );
}

export function useWorkflow(): WorkflowContextValue {
  const ctx = useContext(WorkflowContext);
  if (!ctx) {
    throw new Error("useWorkflow must be used within WorkflowProvider");
  }
  return ctx;
}
