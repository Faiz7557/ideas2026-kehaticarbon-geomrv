"use client";

import { BadgeCheck, CircleCheck, CircleX, Clock3, Eye, OctagonAlert, TriangleAlert, type LucideIcon } from "lucide-react";
import { STATUS, type StatusIcon, type StatusKey } from "@/lib/status";
import { useT } from "./lang";

const ICONS: Record<StatusIcon, LucideIcon> = {
  "octagon-alert": OctagonAlert,
  "circle-x": CircleX,
  "triangle-alert": TriangleAlert,
  eye: Eye,
  "circle-check": CircleCheck,
  "badge-check": BadgeCheck,
  "clock-3": Clock3,
};

export function StatusChip({ status, label }: { status: StatusKey; label?: string }) {
  const t = useT();
  const s = STATUS[status];
  const Icon = ICONS[s.icon];
  return (
    <span
      className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[12px] font-medium leading-[18px]"
      style={{ background: s.soft, color: s.ink }}
    >
      <Icon aria-hidden size={14} style={{ color: s.color }} />
      {label ?? t(s.id, s.en)}
    </span>
  );
}
