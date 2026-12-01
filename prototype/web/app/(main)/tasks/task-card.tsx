"use client";

import Link from "next/link";
import { useState } from "react";
import { ActivityLog } from "@/components/ui/activity-log";
import { useLang, useMe, useT } from "@/components/ui/lang";
import { StatusChip } from "@/components/ui/status-chip";
import { api, ApiError } from "@/lib/api";
import { daysLeft, formatNum } from "@/lib/format";

export interface Task {
  id: string; kind: string; ref_id: string; assignee_role: string; title_id: string; title_en: string; due_on: string | null;
  proposal?: { id: string; run_id: string; state: string; label: string; target_id: string; created_by_name: string; note: string | null };
}

// App Flow §4.1: the actions each role can take from a state; `note` = note required.
const ACTIONS: Record<string, { to: string; role: string; id: string; en: string; note?: boolean; primary?: boolean }[]> = {
  draft: [{ to: "land_review", role: "perencana", id: "Ajukan ulang", en: "Resubmit", primary: true }],
  land_review: [
    { to: "hsse_review", role: "lahan", id: "Teruskan ke HSSE", en: "Forward to HSSE", primary: true },
    { to: "draft", role: "lahan", id: "Kembalikan ke perencana", en: "Return to planner", note: true },
  ],
  hsse_review: [
    { to: "mgmt_review", role: "hsse", id: "Teruskan ke Manajer", en: "Forward to Manager", primary: true },
    { to: "draft", role: "hsse", id: "Kembalikan ke perencana", en: "Return to planner", note: true },
  ],
  mgmt_review: [
    { to: "approved", role: "manajer", id: "Setujui lokasi", en: "Approve site", primary: true },
    { to: "rejected", role: "manajer", id: "Tolak", en: "Reject", note: true },
  ],
};

export function TaskCard({ task, onDone }: { task: Task; onDone: () => void }) {
  const t = useT();
  const lang = useLang();
  const me = useMe();
  const [note, setNote] = useState("");
  const [needNote, setNeedNote] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const p = task.proposal;
  const days = task.due_on ? daysLeft(task.due_on) : null;
  const actions = (p ? ACTIONS[p.state] ?? [] : []).filter((a) => me && (a.role === me.role || me.role === "admin"));

  async function go(to: string, requiresNote?: boolean) {
    if (requiresNote && !note.trim()) return setNeedNote(to);
    setBusy(true);
    setError(null);
    try {
      await api(`/v1/proposals/${p!.id}/transition`, { method: "POST", json: { to, note: note.trim() || null } });
      onDone();
    } catch (e) {
      setError(e instanceof ApiError ? t(e.body.message_id, e.body.message_en) : t("Gagal.", "Failed."));
    } finally {
      setBusy(false);
    }
  }

  return (
    <article className="rounded-[14px] border border-line bg-panel p-4 shadow-[var(--shadow)]">
      <header className="flex flex-wrap items-center gap-2">
        <h3 className="text-[15px] font-semibold text-ink">{t(task.title_id, task.title_en)}</h3>
        {days !== null && (
          <StatusChip status={days <= 3 ? "perlu_cek" : "menunggu"} label={t(`Tenggat ${task.due_on} · ${formatNum(days, lang, 0)} hari lagi`, `Due ${task.due_on} · ${formatNum(days, lang, 0)} days left`)} />
        )}
      </header>
      {p && (
        <p className="mt-1 text-[13px] text-ink-2">
          {t("Diajukan oleh", "Proposed by")} {p.created_by_name} · <Link className="underline" href={`/siting/runs/${p.run_id}`}>{t(`Lihat lokasi ${p.label} di peta`, `See site ${p.label} on the map`)}</Link>
        </p>
      )}
      {actions.length > 0 && (
        <div className="mt-3 space-y-2">
          {(needNote || actions.some((a) => a.note)) && (
            <label className="block text-[12px] font-medium text-ink-3">{t("Catatan", "Note")}{needNote ? t(" (wajib)", " (required)") : ""}
              <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={2} className="mt-1 block w-full rounded-[10px] border border-line-2 bg-panel p-2 text-[13px] text-ink" />
            </label>
          )}
          <div className="flex flex-wrap gap-2">
            {actions.map((a) => (
              <button key={a.to} type="button" disabled={busy} onClick={() => go(a.to, a.note)}
                className={a.primary ? "h-10 rounded-[10px] bg-ink px-4 text-[13px] font-semibold text-white disabled:opacity-60" : "h-10 rounded-[10px] px-3 text-[13px] font-medium text-ink-2 underline disabled:opacity-60"}>
                {t(a.id, a.en)}
              </button>
            ))}
          </div>
        </div>
      )}
      {error && <p role="alert" className="mt-2 text-[13px] text-act-ink">{error}</p>}
      {p && <details className="mt-3"><summary className="cursor-pointer text-[12px] font-medium text-ink-3">{t("Riwayat", "History")}</summary><ActivityLog entity="proposal" id={p.id} /></details>}
    </article>
  );
}
