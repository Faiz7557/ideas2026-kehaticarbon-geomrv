"use client";

import { Provenance } from "@/components/ui/provenance";
import { useLang, useT } from "@/components/ui/lang";
import { formatNum, formatRp } from "@/lib/format";
import type { ParamsPayload, RunView } from "@/lib/siting/client";
import { COMPONENT_STYLE } from "./cost-bar";

const SHOWN = ["tarif_pnbp_rp_ha_th", "sisa_izin_th", "harga_karbon_rp_t", "rasio_lahan_pengganti", "harga_lahan_rp_ha", "v_bio_rp_ha", "biaya_konstruksi_rp_ha", "lereng_maks_deg", "buffer_permukiman_m"];

/** "Lihat perhitungan": closed by default (Design Brief §2.2). */
export function MathPanel({ run, params, carbonRpT }: { run: RunView; params: ParamsPayload; carbonRpT: number }) {
  const t = useT();
  const lang = useLang();
  const classes = Object.fromEntries(params.carbon_classes.map((c) => [c.id, t(c.name_id, c.name_en)]));
  return (
    <details className="rounded-[14px] border border-line bg-panel p-4">
      <summary className="cursor-pointer text-[14px] font-semibold text-ink">{t("Lihat perhitungan", "Show the calculation")}</summary>
      <p className="mt-3 font-mono text-[12px] leading-5 text-ink-2">
        c<sub>i</sub> = PNBP<sub>i</sub> + p<sub>c</sub>·ΔCO₂<sub>i</sub> + R<sub>LSD,i</sub> + V<sub>bio</sub>·I<sub>b,i</sub> + K<sub>i</sub> · D<sub>w</sub> = Σ A<sub>k</sub>(C<sub>k</sub>−C<sub>pad</sub>)·44/12 + V·t·EF
      </p>
      <div className="mt-3 overflow-x-auto">
        <table className="tabular w-full min-w-[520px] text-[12px]">
          <thead className="text-left text-ink-3">
            <tr><th className="py-1 font-medium">{t("Komponen", "Component")}</th>{run.options.map((o) => <th key={o.label} className="py-1 text-right font-medium">{o.label}</th>)}</tr>
          </thead>
          <tbody>
            {Object.keys(COMPONENT_STYLE).map((k) => (
              <tr key={k} className="border-t border-line">
                <td className="py-1"><span className="mr-1.5 inline-block size-2 rounded-full" style={{ background: COMPONENT_STYLE[k].color }} />{t(COMPONENT_STYLE[k].id, COMPONENT_STYLE[k].en)}</td>
                {run.options.map((o) => <td key={o.label} className="py-1 text-right">{formatRp(o.cost_components[k] ?? 0, lang)}</td>)}
              </tr>
            ))}
            {[...new Set(run.options.flatMap((o) => Object.keys(o.area_by_class)))].map((c) => (
              <tr key={c} className="border-t border-line text-ink-2">
                <td className="py-1">{classes[c] ?? c} (ha)</td>
                {run.options.map((o) => <td key={o.label} className="py-1 text-right">{formatNum(o.area_by_class[c] ?? 0, lang, 2)}</td>)}
              </tr>
            ))}
            <tr className="border-t border-line text-ink-2">
              <td className="py-1">{t("Solar rig (tCO₂, sama untuk semua opsi)", "Rig diesel (tCO₂, same for all)")}</td>
              {run.options.map((o) => <td key={o.label} className="py-1 text-right">{formatNum(run.diesel_t, lang, 0)}</td>)}
            </tr>
          </tbody>
        </table>
      </div>
      <h4 className="mt-4 text-[12px] font-semibold text-ink-2">{t("Kandidat gugur", "Rejected candidates")}</h4>
      <p className="text-[12px] text-ink-2">{Object.entries(run.rejected_counts).filter(([, n]) => n > 0).map(([k, n]) => `${k} ${formatNum(n, lang, 0)}`).join(" · ") || "—"}</p>
      <h4 className="mt-4 text-[12px] font-semibold text-ink-2">{t("Parameter efektif", "Effective parameters")}</h4>
      <ul className="mt-1 grid gap-1 text-[12px] sm:grid-cols-2">
        {params.parameters.filter((p) => SHOWN.includes(p.key)).map((p) => (
          <li key={p.key} className="flex items-center gap-2">
            <span className="flex-1 text-ink-2">{t(p.label_id, p.label_en)}</span>
            <span className="tabular text-ink">{p.key === "harga_karbon_rp_t" ? formatNum(carbonRpT, lang, 0) : formatNum(p.value, lang, 2)} {p.unit}</span>
            <Provenance kind={p.provenance} />
          </li>
        ))}
      </ul>
      <p className="mt-3 text-[11px] text-ink-3">{t(`Sumber karbon: kelas FRL KLHK 2022. Waktu hitung ${run.compute_ms} ms.`, `Carbon source: KLHK 2022 FRL classes. Compute time ${run.compute_ms} ms.`)}</p>
    </details>
  );
}
