import type { Metadata, Viewport } from "next";
import "@fontsource/instrument-serif/latin-400.css";
import "@fontsource/dm-sans/latin-400.css";
import "@fontsource/dm-sans/latin-600.css";
import "./globals.css";

const base = process.env.SITE_URL || (process.env.VERCEL_PROJECT_PRODUCTION_URL && `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}`) || "http://localhost:3000";
const title = "AI Launch Video Kit | Make a cinematic launch video";
const description = "Create a cinematic launch video from a product brief or script. Get the free AI prompt, agent skill and editing tools from @edwieeee.";
export const metadata: Metadata = {
  metadataBase: new URL(base), title, description, alternates: { canonical: "/" },
  openGraph: { type: "website", siteName: "AI Launch Video Kit", title, description, url: "/", images: [{ url: "/film/social.jpg", width: 1200, height: 630, alt: "AI Launch Video Kit by @edwieeee" }] },
  twitter: { card: "summary_large_image", creator: "@edwieeee", title, description, images: ["/film/social.jpg"] }
};
export const viewport: Viewport = { themeColor: "#f8faf9" };
export default function RootLayout({children}: Readonly<{children: React.ReactNode}>) {
  return <html lang="en"><body>{children}</body></html>;
}

