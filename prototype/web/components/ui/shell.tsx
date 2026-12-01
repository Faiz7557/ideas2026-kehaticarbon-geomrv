"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import {
  BookOpen, ClipboardList, Coins, Ellipsis, History, Languages, LogOut, MapPinned, Radar, ShieldCheck, Sprout, TreePine,
  type LucideIcon,
} from "lucide-react";
import { api, type Me, type Role } from "@/lib/api";
import type { Lang } from "@/lib/format";
import { LANG_COOKIE } from "@/lib/i18n";
import { LangProvider, MeProvider, useT } from "./lang";

interface NavItem { href: string; id: string; en: string; icon: LucideIcon }
interface NavGroup { id: string; en: string; items: NavItem[] }

// App Flow §1: four question groups + tasks.
const GROUPS: NavGroup[] = [
  { id: "Di mana membor?", en: "Where to drill?", items: [
    { href: "/siting", id: "Smart Siting", en: "Smart Siting", icon: MapPinned },
    { href: "/baseline", id: "Peta Karbon", en: "Carbon Map", icon: TreePine },
  ] },
  { id: "Apa dampaknya?", en: "What is the impact?", items: [
    { href: "/ledger", id: "Buku Karbon Sumur", en: "Well Carbon Ledger", icon: BookOpen },
    { href: "/economics", id: "Simulasi Ekonomi", en: "Economics", icon: Coins },
  ] },
  { id: "Apakah kita patuh?", en: "Are we compliant?", items: [
    { href: "/watch", id: "Footprint Watch", en: "Footprint Watch", icon: Radar },
    { href: "/restoration", id: "Restorasi MRV", en: "Restoration MRV", icon: Sprout },
  ] },
  { id: "Bisakah dipercaya?", en: "Can we trust it?", items: [
    { href: "/retro", id: "Retrospektif", en: "Retrospective", icon: History },
    { href: "/trust", id: "Cek Data", en: "Data Check", icon: ShieldCheck },
  ] },
];
const TASKS: NavItem = { href: "/tasks", id: "Tugas", en: "Tasks", icon: ClipboardList };
const MOBILE: NavItem[] = [GROUPS[0].items[0], TASKS, GROUPS[2].items[0], { href: "/trust", id: "Lainnya", en: "More", icon: Ellipsis }];

const ROLE_LABEL: Record<Role, [string, string]> = {
  perencana: ["Perencana Sumur", "Well Planner"],
  lahan: ["Lahan & Perizinan", "Land & Permitting"],
  hsse: ["HSSE / Lingkungan", "HSSE / Environment"],
  manajer: ["Manajer Keberlanjutan", "Sustainability Manager"],
  verifikator: ["Verifikator", "Verifier"],
  admin: ["Administrator", "Administrator"],
};

export function Shell({ me, lang, children }: { me: Me; lang: Lang; children: React.ReactNode }) {
  return (
    <LangProvider lang={lang}>
      <MeProvider me={me}>
        <ShellInner me={me} lang={lang}>{children}</ShellInner>
      </MeProvider>
    </LangProvider>
  );
}

function ShellInner({ me, lang, children }: { me: Me; lang: Lang; children: React.ReactNode }) {
  const t = useT();
  const pathname = usePathname();
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const active = (href: string) => pathname === href || pathname.startsWith(`${href}/`);

  function switchRole(role: Role) {
    setError(null);
    startTransition(async () => {
      try {
        await api("/v1/auth/switch", { method: "POST", json: { role } });
        router.refresh();
      } catch {
        setError(t("Gagal mengganti peran.", "Could not switch role."));
      }
    });
  }

  function toggleLang() {
    document.cookie = `${LANG_COOKIE}=${lang === "id" ? "en" : "id"}; path=/; max-age=31536000; samesite=lax`;
    router.refresh();
  }

  async function logout() {
    await api("/v1/auth/logout", { method: "POST" }).catch(() => null);
    router.replace("/login");
  }

  const link = (item: NavItem) => (
    <Link
      key={item.href}
      href={item.href}
      aria-current={active(item.href) ? "page" : undefined}
      className={`flex min-h-10 items-center gap-2.5 rounded-[10px] px-3 text-[14px] ${
        active(item.href) ? "bg-accent-soft font-semibold text-accent" : "text-ink-2 hover:bg-rail"
      }`}
    >
      <item.icon aria-hidden size={16} />
      {t(item.id, item.en)}
    </Link>
  );

  return (
    <div className="min-h-dvh md:grid md:grid-cols-[248px_1fr]">
      <aside className="hidden border-r border-line bg-chrome md:sticky md:top-0 md:flex md:h-dvh md:flex-col">
        <div className="px-5 pb-3 pt-5">
          <div className="text-[15px] font-[650] text-chrome-ink">KehatiCarbon GeoMRV</div>
          <div className="text-[12px] leading-4 text-ink-2">{t("Pengeboran rendah karbon", "Low-carbon drilling")}</div>
        </div>
        <nav aria-label={t("Navigasi utama", "Main navigation")} className="flex-1 space-y-4 overflow-y-auto px-3 py-2">
          {GROUPS.map((g) => (
            <div key={g.id}>
              <div className="px-3 pb-1 text-[12px] font-medium leading-4 text-ink-2">{t(g.id, g.en)}</div>
              <div className="space-y-0.5">{g.items.map(link)}</div>
            </div>
          ))}
          <div className="border-t border-line pt-3">{link(TASKS)}</div>
        </nav>
        <div className="space-y-3 border-t border-line p-4">
          <div>
            <div className="text-[14px] font-semibold text-ink">{me.display_name}</div>
            <div className="text-[12px] leading-4 text-ink-2">{t(me.title_id, me.title_en)}</div>
          </div>
          {me.is_demo && (
            <label className="block text-[12px] font-medium text-ink-2">
              {t("Ganti peran (demo)", "Switch role (demo)")}
              <select
                value={me.role}
                disabled={pending}
                onChange={(e) => switchRole(e.target.value as Role)}
                className="mt-1 block h-10 w-full rounded-[10px] border border-line-2 bg-panel px-2 text-[14px] text-ink"
              >
                {(Object.keys(ROLE_LABEL) as Role[]).filter((r) => r !== "admin" || me.role === "admin").map((r) => (
                  <option key={r} value={r}>{t(...ROLE_LABEL[r])}</option>
                ))}
              </select>
            </label>
          )}
          {me.role === "admin" && (
            <button type="button" disabled={pending} onClick={() => startTransition(async () => { await api("/v1/admin/reset-demo", { method: "POST" }).catch(() => setError(t("Reset gagal.", "Reset failed."))); router.refresh(); })}
              className="h-10 w-full rounded-[10px] border border-line-2 text-[13px] font-medium text-ink hover:bg-rail">{t("Reset demo", "Reset demo")}</button>
          )}
          {error && <p role="alert" className="text-[12px] text-act-ink">{error}</p>}
          <div className="flex items-center gap-2">
            <button type="button" onClick={toggleLang} className="inline-flex h-10 items-center gap-1.5 rounded-[10px] border border-line-2 px-3 text-[13px] font-medium text-ink hover:bg-rail">
              <Languages aria-hidden size={15} /> {lang === "id" ? "EN" : "ID"}
            </button>
            <span className="inline-flex h-7 items-center rounded-full bg-rail px-2.5 font-mono text-[12px] text-ink-2" title={t("Area uji aktif", "Active test area")}>AOI bjn</span>
            <button type="button" onClick={logout} aria-label={t("Keluar", "Sign out")} className="ml-auto grid size-10 place-items-center rounded-[10px] text-ink-2 hover:bg-rail">
              <LogOut aria-hidden size={16} />
            </button>
          </div>
        </div>
      </aside>

      <main className="min-w-0 px-4 pb-24 pt-5 md:px-8 md:pb-10 md:pt-7">{children}</main>

      <nav data-qa-layer="bottom-nav" aria-label={t("Navigasi bawah", "Bottom navigation")} className="fixed inset-x-0 bottom-0 z-20 grid grid-cols-4 border-t border-line bg-panel md:hidden">
        {MOBILE.map((item) => (
          <Link
            key={item.id}
            href={item.href}
            aria-current={active(item.href) ? "page" : undefined}
            className={`flex min-h-14 flex-col items-center justify-center gap-0.5 text-[12px] ${active(item.href) ? "font-semibold text-accent" : "text-ink-3"}`}
          >
            <item.icon aria-hidden size={18} />
            {t(item.id, item.en)}
          </Link>
        ))}
      </nav>
    </div>
  );
}
