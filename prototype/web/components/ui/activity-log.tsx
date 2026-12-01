"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useLang, useT } from "./lang";

interface Entry { seq: number; at: string; verb: string; detail: Record<string, string | null>; actor: string | null; actor_role: string | null }

const STATE: Record<string, [string, string]> = {
  draft: ["draf", "draft"], land_review: ["tinjauan lahan", "land review"], hsse_review: ["tinjauan HSSE", "HSSE review"],
  mgmt_review: ["tinjauan manajer", "manager review"], approved: ["disetujui", "approved"], rejected: ["ditolak", "rejected"],
};

/** Append-only audit trail for one entity. */
export function ActivityLog({ entity, id }: { entity: string; id: string }) {
  const t = useT();
  const lang = useLang();
  const [rows, setRows] = useState<Entry[]>([]);
  useEffect(() => {
    api<{ activity: Entry[] }>(`/v1/activity?entity=${entity}&id=${id}`).then((r) => setRows(r.activity)).catch(() => null);
  }, [entity, id]);
  const st = (s?: string | null) => (s && STATE[s] ? t(...STATE[s]) : s ?? "");
  return (
    <ol className="mt-2 space-y-1.5 border-l border-line-2 pl-3 text-[12px] text-ink-2">
      {rows.map((r) => (
        <li key={r.seq}>
          <span className="font-mono text-ink-3">{new Date(r.at).toLocaleString(lang === "id" ? "id-ID" : "en-GB", { dateStyle: "short", timeStyle: "short" })}</span>{" "}
          <b className="text-ink">{r.actor ?? "—"}</b>{" "}
          {r.verb === "created" ? t("membuat", "created") : `${st(r.detail.from)} → ${st(r.detail.to)}`}
          {r.detail.note ? <> · “{r.detail.note}”</> : null}
        </li>
      ))}
    </ol>
  );
}
