"use client";

import { Provenance, type ProvenanceKind } from "@/components/ui/provenance";
import { useT } from "@/components/ui/lang";

interface Item { swatch: React.CSSProperties; id: string; en: string; tag: ProvenanceKind }

/** Map legend: every layer carries its origin tag (Design Brief §4). */
export function Legend({ forestDemo = true, extra = [] }: { forestDemo?: boolean; extra?: Item[] }) {
  const t = useT();
  const items: Item[] = [
    { swatch: { border: "1.5px dashed #1D5C3C" }, id: "Kawasan hutan", en: "Forest area", tag: forestDemo ? "demo" : "fakta" },
    { swatch: { background: "repeating-linear-gradient(135deg,#B86E00 0 2px,transparent 2px 6px)", border: "1px solid #B86E00" }, id: "LSD (Demo)", en: "Protected rice field (Demo)", tag: "demo" },
    { swatch: { background: "rgb(107 110 118 / .35)" }, id: "Permukiman (kendala)", en: "Settlement (constraint)", tag: "fakta" },
    { swatch: { border: "2px dotted #0B6F64" }, id: "Bank restorasi Kehati", en: "Kehati restoration bank", tag: "demo" },
    ...extra,
  ];
  return (
    <ul data-qa-layer="legend" className="space-y-1.5 rounded-[10px] border border-line bg-panel/95 p-3 text-[12px] leading-4 text-ink-2 shadow-[var(--shadow-float)]">
      {items.map((i) => (
        <li key={i.id} className="flex items-center gap-2">
          <span aria-hidden className="inline-block size-3.5 shrink-0 rounded-[3px]" style={i.swatch} />
          <span className="flex-1">{t(i.id, i.en)}</span>
          <Provenance kind={i.tag} />
        </li>
      ))}
    </ul>
  );
}
