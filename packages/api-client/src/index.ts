// Cliente tipado de la API. Los tipos se generan con `make gen-client` (requiere la API corriendo).
// Cuando exista src/schema.d.ts:
//   import type { paths } from "./schema";
//   export const api = createClient<paths>({ baseUrl: "/api" });
import createClient from "openapi-fetch";

export const api = createClient({ baseUrl: "/api" });
