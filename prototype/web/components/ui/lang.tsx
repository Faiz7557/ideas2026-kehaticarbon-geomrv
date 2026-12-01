"use client";

import { createContext, useContext } from "react";
import type { Me } from "@/lib/api";
import type { Lang } from "@/lib/format";
import { makeT } from "@/lib/i18n";

const LangContext = createContext<Lang>("id");
const MeContext = createContext<Me | null>(null);

export function MeProvider({ me, children }: { me: Me; children: React.ReactNode }) {
  return <MeContext.Provider value={me}>{children}</MeContext.Provider>;
}

/** Signed-in user (role decides which action buttons render; the API still enforces it). */
export function useMe(): Me | null {
  return useContext(MeContext);
}

export function LangProvider({ lang, children }: { lang: Lang; children: React.ReactNode }) {
  return <LangContext.Provider value={lang}>{children}</LangContext.Provider>;
}

export function useLang(): Lang {
  return useContext(LangContext);
}

export function useT() {
  return makeT(useLang());
}
