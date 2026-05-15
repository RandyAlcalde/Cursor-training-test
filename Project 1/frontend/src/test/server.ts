import { setupServer } from "msw/node";

import { parseCharterHandlers } from "./handlers";

export const server = setupServer(...parseCharterHandlers);
