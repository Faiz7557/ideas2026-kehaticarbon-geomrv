// One status language for the whole app (Design Brief §3): colour + icon + word, never colour alone.
export type StatusKey =
  | "pelanggaran" | "gagal" | "perlu_cek" | "pantau" | "aman" | "lolos" | "terverifikasi" | "menunggu";

export type StatusIcon = "octagon-alert" | "circle-x" | "triangle-alert" | "eye" | "circle-check" | "badge-check" | "clock-3";

export interface StatusStyle {
  color: string; // CSS var for icon/border
  soft: string; // CSS var for background
  ink: string; // CSS var for text (>= 4.5:1 on soft)
  icon: StatusIcon;
  id: string;
  en: string;
}

export const STATUS: Record<StatusKey, StatusStyle> = {
  pelanggaran: { color: "var(--act)", soft: "var(--act-soft)", ink: "var(--act-ink)", icon: "octagon-alert", id: "Pelanggaran", en: "Breach" },
  gagal: { color: "var(--act)", soft: "var(--act-soft)", ink: "var(--act-ink)", icon: "circle-x", id: "Gagal", en: "Failed" },
  perlu_cek: { color: "var(--plan)", soft: "var(--plan-soft)", ink: "var(--plan-ink)", icon: "triangle-alert", id: "Perlu cek", en: "Check" },
  pantau: { color: "var(--watch)", soft: "var(--watch-soft)", ink: "var(--watch-ink)", icon: "eye", id: "Pantau", en: "Watch" },
  aman: { color: "var(--ok)", soft: "var(--ok-soft)", ink: "var(--ok-ink)", icon: "circle-check", id: "Aman", en: "OK" },
  lolos: { color: "var(--ok)", soft: "var(--ok-soft)", ink: "var(--ok-ink)", icon: "circle-check", id: "Lolos", en: "Passed" },
  terverifikasi: { color: "var(--verified)", soft: "var(--verified-soft)", ink: "var(--verified)", icon: "badge-check", id: "Terverifikasi", en: "Verified" },
  menunggu: { color: "var(--idle)", soft: "var(--idle-soft)", ink: "var(--ink-2)", icon: "clock-3", id: "Menunggu", en: "Pending" },
};

/** Well status -> status language (App Flow §4.2). */
export const WELL_STATUS: Record<string, [StatusKey, string, string]> = {
  planned: ["menunggu", "Rencana", "Planned"], drilling: ["pantau", "Pengeboran", "Drilling"],
  completed: ["lolos", "Selesai bor", "Completed"], restored: ["terverifikasi", "Dipulihkan", "Restored"],
};
