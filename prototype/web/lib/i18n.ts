import type { Lang } from "./format";

export type { Lang };
export const LANG_COOKIE = "kc_lang";

export function parseLang(v: string | undefined | null): Lang {
  return v === "en" ? "en" : "id";
}

/** Returns `t(id, en)` bound to a language. Server: from the kc_lang cookie; client: `useT()`. */
export function makeT(lang: Lang) {
  return function t(id: string, en: string): string {
    return lang === "en" ? en : id;
  };
}

export type T = ReturnType<typeof makeT>;
