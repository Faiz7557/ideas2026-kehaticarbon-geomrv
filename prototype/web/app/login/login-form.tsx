"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { makeT, parseLang, LANG_COOKIE } from "@/lib/i18n";

const ACCOUNTS = [
  { login: "raka@kehaticarbon.demo", id: "Raka · Perencana Sumur", en: "Raka · Well Planner" },
  { login: "sari@kehaticarbon.demo", id: "Sari · Lahan & Perizinan", en: "Sari · Land & Permitting" },
  { login: "bayu@kehaticarbon.demo", id: "Bayu · HSSE / Lingkungan", en: "Bayu · HSSE / Environment" },
  { login: "laras@kehaticarbon.demo", id: "Laras · Manajer Keberlanjutan", en: "Laras · Sustainability Manager" },
  { login: "dewi@kehaticarbon.demo", id: "Dewi · Verifikator", en: "Dewi · Verifier" },
];

function readLang() {
  if (typeof document === "undefined") return "id" as const;
  const m = document.cookie.match(new RegExp(`(?:^|; )${LANG_COOKIE}=([^;]*)`));
  return parseLang(m?.[1]);
}

/** Only same-site relative paths are allowed as the post-login destination. */
function safeNext(v: string | null): string {
  return v && v.startsWith("/") && !v.startsWith("//") ? v : "/siting";
}

export function LoginForm() {
  const lang = readLang();
  const t = makeT(lang);
  const router = useRouter();
  const next = safeNext(useSearchParams().get("next"));
  const [login, setLogin] = useState(ACCOUNTS[0].login);
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [waking, setWaking] = useState(false);

  // The free API host sleeps after 15 min idle (~1 min to wake). Start waking it as soon as the page opens.
  useEffect(() => {
    fetch("/api/v1/healthz", { cache: "no-store" }).catch(() => null);
  }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    const deadline = Date.now() + 90_000;
    for (;;) {
      try {
        await api("/v1/auth/login", { method: "POST", json: { login, password } });
        router.replace(next);
        router.refresh();
        return;
      } catch (err) {
        // Network errors and 5xx mean the server is still waking up: retry quietly until the deadline.
        const transient = !(err instanceof ApiError) || err.status >= 500;
        if (transient && Date.now() < deadline) {
          setWaking(true);
          await new Promise((r) => setTimeout(r, 4000));
          continue;
        }
        setWaking(false);
        setError(err instanceof ApiError && err.status < 500 ? t(err.body.message_id, err.body.message_en) : t("Server tidak dapat dihubungi. Coba lagi sebentar.", "Cannot reach the server. Try again shortly."));
        setBusy(false);
        return;
      }
    }
  }

  const field = "mt-1 block h-11 w-full rounded-[10px] border border-line-2 bg-panel px-3 text-[14px] text-ink";
  return (
    <form onSubmit={submit} className="space-y-4">
      <label className="block text-[13px] font-medium text-ink-2">
        {t("Akun demo", "Demo account")}
        <select value={login} onChange={(e) => setLogin(e.target.value)} className={field}>
          {ACCOUNTS.map((a) => (
            <option key={a.login} value={a.login}>{t(a.id, a.en)}</option>
          ))}
        </select>
      </label>
      <label className="block text-[13px] font-medium text-ink-2">
        {t("Kata sandi", "Password")}
        <input type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} className={field} />
      </label>
      {waking && !error && <p role="status" className="rounded-[10px] bg-plan-soft px-3 py-2 text-[13px] text-plan-ink">{t("Server sedang dibangunkan, biasanya ±1 menit…", "Waking the server, usually about a minute…")}</p>}
      {error && <p role="alert" className="rounded-[10px] bg-act-soft px-3 py-2 text-[13px] text-act-ink">{error}</p>}
      <button type="submit" disabled={busy} className="h-11 w-full rounded-[10px] bg-ink text-[14px] font-semibold text-white disabled:opacity-60">
        {busy ? (waking ? t("Menunggu server…", "Waiting for server…") : t("Memeriksa…", "Checking…")) : t("Masuk", "Sign in")}
      </button>
      <p className="text-[12px] leading-4 text-ink-3">
        {t("Semua lokasi, izin, dan target di aplikasi ini adalah data Demo, bukan lokasi PHE yang sebenarnya.", "All sites, permits, and targets in this app are Demo data, not actual PHE locations.")}
      </p>
    </form>
  );
}
