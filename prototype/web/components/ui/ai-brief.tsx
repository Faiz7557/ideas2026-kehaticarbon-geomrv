"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useLang, useT } from "./lang";

/** AI-written summary of engine facts; shows a "template" chip when no model wrote it (App Flow §5). */
export function AiBrief({ endpoint, body }: { endpoint: "/v1/ai/siting-brief" | "/v1/ai/memo"; body: Record<string, unknown> | null }) {
  const t = useT();
  const lang = useLang();
  const [out, setOut] = useState<{ text: string; source: string } | null>(null);
  const key = body ? JSON.stringify(body) : null;
  useEffect(() => {
    if (!key) return;
    let live = true;
    api<{ text: string; source: string }>(endpoint, { method: "POST", json: { ...JSON.parse(key), lang } })
      .then((r) => live && setOut(r))
      .catch(() => null);
    return () => {
      live = false;
    };
  }, [endpoint, key, lang]);
  if (!out) return null;
  return (
    <aside className="rounded-[14px] border border-line bg-panel-2 p-4 text-[14px] leading-6 text-ink-2">
      <div className="mb-1 flex items-center gap-2 text-[12px] font-medium text-ink-3">
        {t("Ringkasan", "Summary")}
        <span className="rounded-full border border-line-2 px-2 text-[11px]">{out.source === "template" ? t("Ditulis dari template", "Written from template") : t("Ditulis AI dari fakta engine", "AI-written from engine facts")}</span>
      </div>
      {out.text}
    </aside>
  );
}
