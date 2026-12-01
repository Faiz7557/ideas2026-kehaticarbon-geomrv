import { Suspense } from "react";
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { Shell } from "@/components/ui/shell";
import { ApiError, apiServer, type Me } from "@/lib/api";
import { LANG_COOKIE, parseLang } from "@/lib/i18n";

// Session and language are request-time data, so they render inside Suspense (Cache Components).
async function SessionShell({ children }: { children: React.ReactNode }) {
  const store = await cookies();
  const lang = parseLang(store.get(LANG_COOKIE)?.value);
  let me: Me;
  try {
    me = await apiServer<Me>("/v1/auth/me", store.toString());
  } catch (e) {
    if (e instanceof ApiError && e.status === 401) redirect("/login");
    throw e;
  }
  return <Shell me={me} lang={lang}>{children}</Shell>;
}

export default function MainLayout({ children }: LayoutProps<"/">) {
  return (
    <Suspense fallback={<div className="min-h-dvh bg-ground" aria-busy="true" />}>
      <SessionShell>{children}</SessionShell>
    </Suspense>
  );
}
