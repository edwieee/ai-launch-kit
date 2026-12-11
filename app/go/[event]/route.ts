import { readFile } from "node:fs/promises";
import path from "node:path";
import { NextRequest, NextResponse } from "next/server";
import { followCookie, kitFile, unlockedState, visitState } from "../../kit-access";

export const dynamic = "force-dynamic";
type Context = { params: Promise<{ event: string }> };
const noStore = { "Cache-Control": "private, no-store" };

function remember(response: NextResponse, req: NextRequest, state: string) {
  response.cookies.set(followCookie, state, {
    path: "/", httpOnly: true, sameSite: "lax", secure: req.nextUrl.protocol === "https:",
    maxAge: 60 * 60 * 24 * 30,
  });
}

export async function GET(req: NextRequest, { params }: Context) {
  const { event } = await params;
  const state = req.cookies.get(followCookie)?.value;

  if (event === "download" || event === "prompt") {
    if (state !== unlockedState) {
      return new Response(null, { status: 303, headers: { ...noStore, Location: "/#get-kit" } });
    }
    const filename = event === "download" ? kitFile : "prompt.txt";
    const file = await readFile(path.join(process.cwd(), "distribution", filename));
    console.info(JSON.stringify({ event: "launch_kit_" + event + "_request" }));
    return new Response(new Uint8Array(file), { headers: {
      ...noStore, "Content-Type": event === "download" ? "application/zip" : "text/plain; charset=utf-8",
      "Content-Disposition": `attachment; filename="${filename}"`,
    }});
  }

  if (event === "follow") {
    const response = NextResponse.redirect("https://x.com/intent/follow?screen_name=edwieeee", { status: 302, headers: noStore });
    if (state !== unlockedState) remember(response, req, visitState);
    console.info(JSON.stringify({ event: "launch_kit_follow_intent" }));
    return response;
  }

  if (event === "share") {
    const query = new URLSearchParams({
      text: "AI Launch Video Kit, a free toolkit for making cinematic launch videos by @edwieeee.",
      url: process.env.SITE_URL || req.nextUrl.origin,
    });
    console.info(JSON.stringify({ event: "launch_kit_share_intent" }));
    return NextResponse.redirect("https://x.com/intent/tweet?" + query, { status: 302, headers: noStore });
  }
  return new Response("Unknown action", { status: 404, headers: noStore });
}

export async function POST(req: NextRequest, { params }: Context) {
  if ((await params).event !== "unlock") return new Response(null, { status: 404 });
  const state = req.cookies.get(followCookie)?.value;
  if (state !== visitState && state !== unlockedState) {
    return new Response(null, { status: 303, headers: { ...noStore, Location: "/?step=follow#get-kit" } });
  }
  const response = new NextResponse(null, { status: 303, headers: { ...noStore, Location: "/#get-kit" } });
  remember(response, req, unlockedState);
  if (state !== unlockedState) console.info(JSON.stringify({ event: "launch_kit_self_confirmed" }));
  return response;
}
