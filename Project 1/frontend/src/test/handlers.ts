import { http, HttpResponse } from "msw";

import { SAMPLE_PARSE } from "./parseFixtures";

/** Minimal empty ZIP (end-of-central-directory only). */
const EMPTY_ZIP = new Uint8Array([
  0x50, 0x4b, 0x05, 0x06, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
  0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
]);

/** Default MSW handler; override per test with `server.use(...)`. */
export const parseCharterHandlers = [
  http.post("/api/parse-charter", async () => HttpResponse.json(SAMPLE_PARSE)),
  http.post("/api/sessions", async () => HttpResponse.json({ session_id: "msw-session-1" })),
  http.post("/api/export/package", async () => {
    return new HttpResponse(EMPTY_ZIP, {
      status: 200,
      headers: {
        "Content-Type": "application/zip",
        "X-Generated-Files": "kickoff_deck.pptx,detailed_timeline.xlsx",
        "X-Excluded-Artifacts": "ms-project-export",
        "X-Confidence-Percent": "82",
        "X-Assumption-Count": "2",
      },
    });
  }),
];
