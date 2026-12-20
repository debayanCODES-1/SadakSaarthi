import { NextResponse } from "next/server";

const API_BASE_URL = process.env.API_BASE_URL ?? "http://127.0.0.1:8000";

async function proxy(request: Request, path: string[]) {
  try {
    const url = `${API_BASE_URL}/v1/${path.map(encodeURIComponent).join("/")}${new URL(request.url).search}`;
    const response = await fetch(url, {
      method: request.method,
      headers: request.method === "GET" ? undefined : { "Content-Type": "application/json" },
      body: request.method === "GET" ? undefined : await request.text(),
      cache: "no-store",
    });
    const payload = await response.text();
    return new NextResponse(payload, {
      status: response.status,
      headers: { "Content-Type": response.headers.get("Content-Type") ?? "application/json" },
    });
  } catch (error) {
    console.error("RakshaDrive API proxy failed", error);
    return NextResponse.json({ error: "Backend API unavailable" }, { status: 503 });
  }
}

type RouteContext = { params: Promise<{ path: string[] }> };

export async function GET(request: Request, context: RouteContext) {
  return proxy(request, (await context.params).path);
}

export async function POST(request: Request, context: RouteContext) {
  return proxy(request, (await context.params).path);
}
