// The only place numbers are formatted (TRD §9). Minus sign is U+2212 and sits before "Rp".
export type Lang = "id" | "en";

const MINUS = "−";
const LOCALE: Record<Lang, string> = { id: "id-ID", en: "en-US" };

const SCALES: { min: number; id: string; en: string }[] = [
  { min: 1e12, id: "triliun", en: "T" },
  { min: 1e9, id: "miliar", en: "B" },
  { min: 1e6, id: "juta", en: "M" },
];

function plain(v: number, lang: Lang, maxDigits: number, minDigits = 0): string {
  return new Intl.NumberFormat(LOCALE[lang], {
    maximumFractionDigits: maxDigits,
    minimumFractionDigits: minDigits,
  }).format(v);
}

/** Rupiah with scale words: "Rp1,2 miliar" / "Rp 1.2 B"; below one million the full amount. */
export function formatRp(v: number, lang: Lang): string {
  const sign = v < 0 ? MINUS : "";
  const abs = Math.abs(v);
  const prefix = lang === "id" ? "Rp" : "Rp ";
  const scale = SCALES.find((s) => abs >= s.min);
  if (!scale) return `${sign}${prefix}${plain(abs, lang, 0)}`;
  const n = plain(abs / scale.min, lang, 1);
  return `${sign}${prefix}${n} ${lang === "id" ? scale.id : scale.en}`;
}

/** Plain number with locale separators; `digits` fixes decimals, otherwise up to 1. */
export function formatNum(v: number, lang: Lang, digits?: number): string {
  const s = plain(Math.abs(v), lang, digits ?? 1, digits ?? 0);
  return v < 0 && s.replace(/[0.,]/g, "") !== "" ? `${MINUS}${s}` : s;
}

/** Decimals for a parameter register value: whole numbers none, small factors two significant digits
 *  (0.00268 -> "0,0027", not "0,00"), everything else two. */
export function paramDigits(v: number): number {
  const a = Math.abs(v);
  if (Number.isInteger(v)) return 0;
  if (a < 0.1) return Math.min(6, Math.ceil(-Math.log10(a)) + 1);
  return 2;
}

/** Calendar days from `today` to an ISO date (YYYY-MM-DD); negative when past. */
export function daysLeft(date: string, today: Date = new Date()): number {
  const [y, m, d] = date.slice(0, 10).split("-").map(Number);
  const target = Date.UTC(y, m - 1, d);
  // Domain dates are WIB calendar days.
  const wib = new Date(today.getTime() + 7 * 3600 * 1000);
  const base = Date.UTC(wib.getUTCFullYear(), wib.getUTCMonth(), wib.getUTCDate());
  return Math.round((target - base) / 86_400_000);
}
