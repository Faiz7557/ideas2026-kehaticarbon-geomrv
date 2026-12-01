"use client";

import { useT } from "./lang";

export type ProvenanceKind = "fakta" | "estimasi" | "asumsi" | "demo";

const HINT: Record<ProvenanceKind, [string, string]> = {
  fakta: ["Dari data publik atau regulasi bersumber", "From public data or a cited regulation"],
  estimasi: ["Keluaran model atau engine", "Model or engine output"],
  asumsi: ["Parameter yang bisa digeser, belum bersumber penuh", "Adjustable parameter, not fully sourced"],
  demo: ["Data dibangkitkan untuk demo, bukan data resmi", "Generated demo data, not official"],
};

/** Origin tag for every headline number (Design Brief §4). */
export function Provenance({ kind }: { kind: ProvenanceKind }) {
  const t = useT();
  const hint = t(...HINT[kind]);
  const base = "inline-flex items-center gap-1 rounded-full px-2 text-[12px] leading-[18px] font-medium";

  if (kind === "fakta") {
    return <span title={hint} className={`${base} border border-line-2 text-ink-3`}>{t("Fakta", "Fact")}</span>;
  }
  if (kind === "estimasi") {
    return <span title={hint} className={`${base} bg-watch-soft text-watch-ink`}>≈ {t("Estimasi", "Estimate")}</span>;
  }
  if (kind === "asumsi") {
    return (
      <span title={hint} className={`${base} bg-plan-soft text-plan-ink`}>
        <span aria-hidden className="grid size-[14px] place-items-center rounded-full border border-current text-[10px] leading-none">A</span>
        {t("Asumsi", "Assumption")}
      </span>
    );
  }
  return <span title={hint} className={`${base} hatch-demo border border-line-2 text-ink-2`}>Demo</span>;
}
