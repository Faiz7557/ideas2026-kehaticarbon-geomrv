"use client";

import { Provenance, type ProvenanceKind } from "./provenance";

interface StatTileProps {
  label: string;
  value: string;
  tag: ProvenanceKind;
  meaning?: string;
  onClick?: () => void;
}

/** KPI tile: label, tabular value, origin tag, one-line meaning. Clickable when it can drill down. */
export function StatTile({ label, value, tag, meaning, onClick }: StatTileProps) {
  const body = (
    <>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[12px] font-medium leading-4 text-ink-3">{label}</span>
        <Provenance kind={tag} />
      </div>
      <div className="tabular mt-2 text-[30px] font-[650] leading-9 text-ink">{value}</div>
      {meaning && <p className="mt-1 text-[12px] leading-4 text-ink-2">{meaning}</p>}
    </>
  );
  const cls = "block w-full rounded-[14px] border border-line bg-panel p-4 text-left shadow-[var(--shadow)]";
  return onClick ? (
    <button type="button" onClick={onClick} className={`${cls} transition-colors hover:border-line-2`}>
      {body}
    </button>
  ) : (
    <div className={cls}>{body}</div>
  );
}
