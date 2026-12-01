"use client";

import { Provenance } from "@/components/ui/provenance";
import { useLang, useT } from "@/components/ui/lang";
import { formatNum, formatRp } from "@/lib/format";
import type { RunOption } from "@/lib/siting/client";
import { CostBar } from "./cost-bar";

export const OPTION_COLOR: Record<string, string> = { K: "#5A5D63", A: "#4B3FC1", B: "#0E8A9A", C: "#A14A8C" };

interface Props {
  o: RunOption;
  maxCost: number;
  selected: boolean;
  onSelect: () => void;
  onPropose?: () => void;
  proposeState?: "idle" | "busy" | "done";
}

export function OptionCard({ o, maxCost, selected, onSelect, onPropose, proposeState = "idle" }: Props) {
  const t = useT();
  const lang = useLang();
  const d = o.delta_vs_conventional;
  const isK = o.rank === 0;
  return (
    <article
      onClick={onSelect}
      aria-current={selected || undefined}
      className={`cursor-pointer rounded-[14px] border bg-panel p-4 shadow-[var(--shadow)] transition-colors ${selected ? "border-accent ring-2 ring-accent/30" : "border-line hover:border-line-2"}`}
    >
      <header className="flex items-center gap-2">
        <span className="grid size-7 place-items-center rounded-full text-[13px] font-bold text-white" style={{ background: OPTION_COLOR[o.label] }}>{o.label}</span>
        <h3 className="text-[14px] font-semibold text-ink">
          {isK ? t("Lokasi konvensional", "Conventional site") : t(`Alternatif ${o.label}`, `Alternative ${o.label}`)}
        </h3>
        <span className="ml-auto font-mono text-[12px] text-ink-3">{formatNum(o.dist_to_target_m, lang, 0)} m</span>
      </header>

      <dl className="tabular mt-3 grid grid-cols-2 gap-x-3 gap-y-1.5 text-[13px]">
        <dt className="text-ink-3">{t("Utang karbon sumur", "Well carbon debt")}</dt>
        <dd className="text-right font-semibold text-ink">{formatNum(o.well_debt_t, lang, 0)} tCO₂</dd>
        <dt className="text-ink-3">{t("Biaya lokasi", "Site cost")}</dt>
        <dd className="text-right font-semibold text-ink">{formatRp(o.cost_rp, lang)}</dd>
        <dt className="text-ink-3">{t("Hutan · LSD", "Forest · LSD")}</dt>
        <dd className="text-right text-ink-2">{formatNum(o.area_forest_ha, lang, 1)} · {formatNum(o.area_lsd_ha, lang, 1)} ha</dd>
        <dt className="text-ink-3">{t("Jalan akses baru", "New access road")}</dt>
        <dd className="text-right text-ink-2">{formatNum(o.road_length_m, lang, 0)} m</dd>
      </dl>

      {!isK && d && (
        <p className={`mt-3 rounded-[10px] px-3 py-2 text-[13px] ${d.co2_t > 0 ? "bg-ok-soft text-ok-ink" : "bg-plan-soft text-plan-ink"}`}>
          {d.co2_t > 0
            ? t(`−${formatNum(d.co2_t, lang, 0)} tCO₂ (−${Math.round(d.debt_pct * 100)}%) · hemat ${formatRp(d.cost_rp, lang)}`,
                `−${formatNum(d.co2_t, lang, 0)} tCO₂ (−${Math.round(d.debt_pct * 100)}%) · saves ${formatRp(d.cost_rp, lang)}`)
            : t(`+${formatNum(-d.co2_t, lang, 0)} tCO₂ · hemat ${formatRp(d.cost_rp, lang)}`, `+${formatNum(-d.co2_t, lang, 0)} tCO₂ · saves ${formatRp(d.cost_rp, lang)}`)}
        </p>
      )}

      <div className="mt-3"><CostBar components={o.cost_components} max={maxCost} /></div>
      <div className="mt-2 flex items-center gap-1.5 text-[11px] text-ink-3">
        <Provenance kind="estimasi" /> {t("luas & karbon", "area & carbon")}
        <Provenance kind="asumsi" /> {t("biaya", "cost")}
      </div>

      {onPropose && !isK && (
        <button
          type="button"
          disabled={proposeState !== "idle"}
          onClick={(e) => {
            e.stopPropagation();
            onPropose();
          }}
          className="mt-3 h-10 w-full rounded-[10px] bg-ink text-[13px] font-semibold text-white disabled:opacity-60"
        >
          {proposeState === "done" ? t("Sudah diajukan", "Proposed") : proposeState === "busy" ? t("Mengajukan…", "Proposing…") : t(`Ajukan lokasi ${o.label}`, `Propose site ${o.label}`)}
        </button>
      )}
    </article>
  );
}
