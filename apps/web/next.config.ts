import type { NextConfig } from "next";
import path from "node:path";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [{ hostname: "placehold.co" }],
  },

  // Produces a minimal, self-contained server bundle (.next/standalone),
  // which is what the Dockerfile copies into the runtime image. Without
  // this, the production image would need the entire node_modules tree.
  output: "standalone",

  // This app lives inside an npm-workspaces monorepo; pin the root
  // explicitly so Next.js doesn't have to infer it from lockfile lookup.
  turbopack: {
    root: path.join(__dirname, "..", ".."),
  },
};

export default nextConfig;
