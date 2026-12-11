import type { NextConfig } from "next";
const config: NextConfig = {
  poweredByHeader: false,
  devIndicators: false,
  outputFileTracingIncludes: {
    "/": ["./distribution/*"],
    "/go/*": ["./distribution/*"],
  },
};
export default config;
