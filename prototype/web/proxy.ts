import { NextResponse, type NextRequest } from "next/server";

// Optimistic gate only: no session cookie -> login. The API still checks every request.
export function proxy(request: NextRequest) {
  if (request.cookies.has("kc_session")) return NextResponse.next();
  const url = request.nextUrl.clone();
  url.pathname = "/login";
  url.search = `?next=${encodeURIComponent(request.nextUrl.pathname)}`;
  return NextResponse.redirect(url);
}

export const config = {
  // `kontur/` = public frame assets shown on the login page itself.
  matcher: ["/((?!login|api|_next/static|_next/image|favicon.ico|kontur/).+)"],
};
