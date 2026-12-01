"use client";

import { PageHeader } from "@/components/ui/page-header";
import { StatTile } from "@/components/ui/stat-tile";
import { StatusChip } from "@/components/ui/status-chip";
import { useLang, useT } from "@/components/ui/lang";
import { formatRp } from "@/lib/format";

// Placeholder for M2 (Task 2.3). Values shown here are the paper's illustrative case (Tabel III/V).
export default function SitingPage() {
  const t = useT();
  const lang = useLang();
  return (
    <>
      <PageHeader
        question={t("Di mana sumur ini paling murah dibor, setelah karbon dan izin dihitung?", "Where is this well cheapest to drill once carbon and permits are priced?")}
        headline={t("Smart Siting sedang dibangun. Peta dan alternatif lokasi muncul di milestone M2.", "Smart Siting is under construction. The map and site options arrive in milestone M2.")}
      />
      <div className="mb-4"><StatusChip status="menunggu" label={t("Kerangka M0", "M0 skeleton")} /></div>
      <div className="grid max-w-4xl gap-3 sm:grid-cols-2 lg:grid-cols-3">
        <StatTile label={t("Utang karbon dipangkas (ilustratif)", "Well carbon debt cut (illustrative)")} value="−48%" tag="estimasi" meaning={t("Paper Tabel III", "Paper Table III")} />
        <StatTile label={t("NPV 5 th, kas (dasar)", "5-yr NPV, cash (base)")} value={formatRp(17.3e9, lang)} tag="asumsi" meaning={t("Paper Tabel V", "Paper Table V")} />
        <StatTile label={t("Target sumur", "Well target")} value="T-01" tag="demo" />
      </div>
    </>
  );
}
