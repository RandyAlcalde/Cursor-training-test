import type { CharterParseResponse } from "../types/charterParse";

export class ParseCharterHttpError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ParseCharterHttpError";
    this.status = status;
  }
}

export async function parseCharterWorkbook(file: File): Promise<CharterParseResponse> {
  const body = new FormData();
  body.append("file", file, file.name);
  const res = await fetch("/api/parse-charter", {
    method: "POST",
    body,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const data = (await res.json()) as { detail?: unknown };
      if (typeof data.detail === "string") {
        detail = data.detail;
      } else if (data.detail != null) {
        detail = JSON.stringify(data.detail);
      }
    } catch {
      /* ignore */
    }
    throw new ParseCharterHttpError(res.status, detail);
  }
  return (await res.json()) as CharterParseResponse;
}
