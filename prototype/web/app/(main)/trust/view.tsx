"use client";

import { useLang, useT } from "@/components/ui/lang";
import { PageHeader } from "@/components/ui/page-header";
import { Provenance, type ProvenanceKind } from "@/components/ui/provenance";
import { StatusChip } from "@/components/ui/status-chip";
import { formatNum, paramDigits } from "@/lib/format";
import { useApi } from "@/lib/use-api";

interface Trust {
  validation_runs: { aoi_id: string; r2: number; rmse: number; bias: number; coverage90: number; gate_r2_min: number; gate_cov_min: number; passed: boolean; reference: string; n_samples: number; method: string }[];
  parameters: { key: string; value: number; unit: string; label_id: string; label_en: string; source_ref: string; provenance: ProvenanceKind }[];
  data_sources: { id: string; name: string; provider: string; license: string; acquired_on: string | null; provenance: ProvenanceKind }[];
  kehati_inventory: { site: string; inventory: string; shannon_h: number; kgc_per_tree_kajian: number; kgc_per_tree_reanalysis: number; stock_tc_kajian: number; stock_tc_reanalysis: number }[];
}

export function TrustPage() {
  const t = useT();
  const lang = useLang();
  const { data } = useApi<Trust>("/v1/trust");
  if (!data) return <div className="h-96 animate-pulse rounded-[14px] bg-rail" aria-busy="true" />;
  const passed = data.validation_runs.filter((v) => v.passed).length;
  return (
    <>
      <PageHeader question={t("Bisakah angka ini dipercaya?", "Can these numbers be trusted?")}
        headline={t(`${passed} dari ${data.validation_runs.length} AOI lolos gerbang validasi model v0. Engine tetap memakai kelas FRL KLHK, bukan model.`,
          `${passed} of ${data.validation_runs.length} AOIs pass the v0 model gate. The engine still uses KLHK FRL classes, not the model.`)} />

      <h2 className="mb-2 text-[15px] font-semibold text-ink">{t("Gerbang validasi (R² ≥ 0,6; cakupan 90% ≥ 0,9)", "Validation gate (R² ≥ 0.6; 90% coverage ≥ 0.9)")}</h2>
      <div className="mb-6 grid gap-3 md:grid-cols-2">
        {data.validation_runs.map((v) => (
          <article key={v.aoi_id} className="rounded-[14px] border border-line bg-panel p-4">
            <header className="flex items-center gap-2"><span className="font-mono text-[13px] text-ink">{v.aoi_id}</span>
              <StatusChip status={v.passed ? "lolos" : "gagal"} /><span className="ml-auto"><Provenance kind="estimasi" /></span></header>
            <dl className="tabular mt-3 grid grid-cols-4 gap-2 text-[13px]">
              {[["R²", v.r2, 3], [t("Cakupan 90%", "90% coverage"), v.coverage90, 3], ["RMSE", v.rmse, 1], ["Bias", v.bias, 1]].map(([k, val, d]) => (
                <div key={k as string}><dt className="text-[11px] text-ink-3">{k}</dt><dd className="font-semibold text-ink">{formatNum(val as number, lang, d as number)}</dd></div>
              ))}
            </dl>
            <p className="mt-2 text-[12px] text-ink-3">{t("Rujukan", "Reference")}: {v.reference} · n = {formatNum(v.n_samples, lang, 0)} · {v.method}</p>
          </article>
        ))}
      </div>

      <h2 className="mb-2 text-[15px] font-semibold text-ink">{t("Jebakan yang kami temukan", "The trap we found")}</h2>
      <article className="mb-6 rounded-[14px] border border-plan/40 bg-plan-soft/40 p-4 text-[13px] text-ink-2">
        {data.kehati_inventory.map((k) => (
          <p key={k.site} className="mb-1"><b className="text-ink">{k.site}</b> ({k.inventory}, H′ {formatNum(k.shannon_h, lang, 2)}):{" "}
            {t(`kajian ${formatNum(k.stock_tc_kajian, lang, 1)} t C → reanalisis ${formatNum(k.stock_tc_reanalysis, lang, 1)} t C (≈${formatNum(k.stock_tc_reanalysis / k.stock_tc_kajian, lang, 0)}×).`,
              `study ${formatNum(k.stock_tc_kajian, lang, 1)} t C → reanalysis ${formatNum(k.stock_tc_reanalysis, lang, 1)} t C (≈${formatNum(k.stock_tc_reanalysis / k.stock_tc_kajian, lang, 0)}×).`)}</p>
        ))}
        <p className="mt-2"><b>{t("Yang akan rusak:", "What would break:")}</b> {t("valuasi manual yang terlalu rendah membuat karbon lahan tampak tak penting dan kredit salah hitung.", "an undervalued manual valuation makes land carbon look negligible and miscounts credits.")}</p>
        <p><b>{t("Yang kami lakukan:", "What we do:")}</b> {t("gerbang validasi wajib dilewati sebelum peta dipakai; kredit dihitung dari batas bawah.", "the validation gate must pass before a map drives decisions; credits use the lower bound.")}</p>
      </article>

      <h2 className="mb-2 text-[15px] font-semibold text-ink">{t("Register parameter", "Parameter register")}</h2>
      <div className="mb-6 overflow-x-auto rounded-[14px] border border-line bg-panel">
        <table className="tabular w-full min-w-[640px] text-[12px]">
          <tbody>
            {data.parameters.map((p) => (
              <tr key={p.key} className="border-b border-line last:border-0">
                <td className="p-2 text-ink">{t(p.label_id, p.label_en)}</td><td className="p-2 text-right">{formatNum(p.value, lang, paramDigits(p.value))} {p.unit}</td>
                <td className="p-2"><Provenance kind={p.provenance} /></td><td className="p-2 text-ink-3">{p.source_ref}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h2 className="mb-2 text-[15px] font-semibold text-ink">{t("Sumber data", "Data sources")}</h2>
      <ul className="grid gap-2 md:grid-cols-2">
        {data.data_sources.map((s) => (
          <li key={s.id} className="rounded-[10px] border border-line bg-panel p-3 text-[12px]">
            <div className="flex items-center gap-2"><b className="text-ink">{s.name}</b><span className="ml-auto"><Provenance kind={s.provenance} /></span></div>
            <div className="text-ink-3">{s.provider} · {s.license}{s.acquired_on ? ` · ${s.acquired_on}` : ""}</div>
          </li>
        ))}
      </ul>
    </>
  );
}
