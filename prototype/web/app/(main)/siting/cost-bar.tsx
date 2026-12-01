"use client";

import { useLang, useT } from "@/components/ui/lang";
import { formatRp } from "@/lib/format";

export const COMPONENT_STYLE: Record<string, { color: string; id: string; en: string }> = {
  pnbp: { color: "#1D5C3C", id: "PNBP hutan", en: "Forest PNBP" },
  karbon: { color: "#4B3FC1", id: "Karbon", en: "Carbon" },
  lsd: { color: "#B86E00", id: "Lahan pengganti LSD", en: "LSD replacement land" },
  bio: { color: "#0E8A9A", id: "Biodiversitas", en: "Biodiversity" },
  konstruksi: { color: "#6E7076", id: "Konstruksi", en: "Construction" },
};

/** Stacked bar of Persamaan 3 components, scaled to the most expensive option shown. */
export function CostBar({ components, max }: { components: Record<string, number>; max: number }) {
  const t = useT();
  const lang = useLang();
  const total = Object.values(components).reduce((s, v) => s + v, 0);
  return (
    <div>
      <div className="flex h-2.5 overflow-hidden rounded-full bg-rail" style={{ width: `${Math.max(8, (total / max) * 100)}%` }} role="img"
        aria-label={Object.entries(components).map(([k, v]) => `${t(COMPONENT_STYLE[k].id, COMPONENT_STYLE[k].en)} ${formatRp(v, lang)}`).join(", ")}>
        {Object.entries(components).map(([k, v]) => v > 0 && (
          <span key={k} title={`${t(COMPONENT_STYLE[k].id, COMPONENT_STYLE[k].en)}: ${formatRp(v, lang)}`} style={{ width: `${(v / total) * 100}%`, background: COMPONENT_STYLE[k].color }} />
        ))}
      </div>
    </div>
  );
}
