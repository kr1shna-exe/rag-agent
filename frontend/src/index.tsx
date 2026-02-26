import { serve } from "bun";
import index from "./index.html";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

const server = serve({
  port: 3000,
  routes: {
    "/api/*": async (req) => {
      const url = new URL(req.url);
      const backendPath = url.pathname.replace(/^\/api/, "");
      const backendUrl = `${BACKEND_URL}${backendPath}${url.search}`;

      const headers = new Headers(req.headers);
      headers.delete("host");

      const proxyRes = await fetch(backendUrl, {
        method: req.method,
        headers,
        body: req.method !== "GET" && req.method !== "HEAD" ? req.body : undefined,
      });

      return new Response(proxyRes.body, {
        status: proxyRes.status,
        headers: proxyRes.headers,
      });
    },

    "/*": index,
  },

  development: process.env.NODE_ENV !== "production" && {
    hmr: true,
    console: true,
  },
});

console.log(`Server running at ${server.url}`);
