// Readability checks run in the browser (spec 2026-12-01-nuansa-kontur §6, criteria 1-3 and 7).
import type { Page } from "@playwright/test";

export type Kind = "hscroll" | "clipped" | "tap" | "overlap" | "space" | "legend";
export type Lang = "id" | "en";
export type Finding = { page: string; width: number; lang: Lang; kind: Kind; selector: string; detail: string };

/** Throws when the page shows an error alert or is still loading data, so a failed page never passes as clean. */
export async function assertPageReady(page: Page): Promise<void> {
  const problem = await page.evaluate(() => {
    const shown = (el: Element) => (el as HTMLElement).offsetParent !== null || getComputedStyle(el).position === "fixed";
    const alert = Array.from(document.querySelectorAll('[role="alert"]')).find((a) => shown(a) && a.textContent!.trim());
    if (alert) return `alert: ${alert.textContent!.trim().slice(0, 120)}`;
    const text = document.body.innerText;
    if (/Memuat data…|Loading data…/.test(text)) return "loading: data still loading";
    return null;
  });
  if (problem) throw new Error(`page not ready (${problem})`);
}

export async function checkPage(page: Page, meta: { page: string; width: number; lang: Lang }): Promise<Finding[]> {
  const raw = await page.evaluate(() => {
    const out: { kind: string; selector: string; detail: string }[] = [];
    const W = window.innerWidth;
    const sel = (el: Element) => {
      const parts: string[] = [];
      for (let e: Element | null = el; e && parts.length < 3 && e !== document.body; e = e.parentElement) {
        const qa = e.getAttribute("data-qa-layer");
        let s = e.tagName.toLowerCase() + (e.id ? `#${e.id}` : qa ? `[data-qa-layer=${qa}]` : e.classList[0] ? `.${e.classList[0]}` : "");
        const sib = e.parentElement ? Array.from(e.parentElement.children).filter((c) => c.tagName === e.tagName) : [];
        if (sib.length > 1) s += `:nth-of-type(${sib.indexOf(e) + 1})`;
        parts.unshift(s);
      }
      return parts.join(" > ");
    };
    const visible = (el: Element) => {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      return r.width > 0 && r.height > 0 && cs.visibility !== "hidden" && cs.display !== "none" && Number(cs.opacity) > 0;
    };
    const hits = (a: DOMRect, b: DOMRect) =>
      Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
    const hidesOverflow = (v: string) => v === "hidden" || v === "clip";

    if (document.documentElement.scrollWidth > W + 1) {
      out.push({ kind: "hscroll", selector: "html", detail: `scrollWidth ${document.documentElement.scrollWidth} > ${W}` });
    }

    const scope = Array.from(document.querySelectorAll("main *, aside *, body > div *")).filter(visible);
    for (const el of scope) {
      const cs = getComputedStyle(el);
      const hasText = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent!.trim());
      if (hasText && (hidesOverflow(cs.overflowX) || hidesOverflow(cs.overflowY))) {
        const ell = cs.textOverflow === "ellipsis" && el.hasAttribute("title");
        if (!ell && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)) {
          out.push({ kind: "clipped", selector: sel(el), detail: `content ${el.scrollWidth}x${el.scrollHeight} > box ${el.clientWidth}x${el.clientHeight}` });
        }
      }
      const inScroller = (() => {
        for (let p = el.parentElement; p; p = p.parentElement) {
          const o = getComputedStyle(p).overflowX;
          if (o === "auto" || o === "scroll") return true;
        }
        return false;
      })();
      if (hasText && el.getBoundingClientRect().right > W + 1 && !el.closest(".maplibregl-map") && !inScroller) {
        out.push({ kind: "clipped", selector: sel(el), detail: `right ${Math.round(el.getBoundingClientRect().right)} > viewport ${W}` });
      }
    }

    // Overlay layers cut by an overflow-hiding ancestor (e.g. a map legend taller than the map).
    const layers = Array.from(document.querySelectorAll(".maplibregl-ctrl-attrib, .maplibregl-ctrl-group, [data-qa-layer]")).filter(visible);
    for (const el of layers) {
      const r = el.getBoundingClientRect();
      for (let p = el.parentElement; p; p = p.parentElement) {
        const cs = getComputedStyle(p);
        if (hidesOverflow(cs.overflowX) || hidesOverflow(cs.overflowY)) {
          const pr = p.getBoundingClientRect();
          if (r.bottom > pr.bottom + 1 || r.right > pr.right + 1 || r.top < pr.top - 1 || r.left < pr.left - 1) {
            out.push({ kind: "clipped", selector: sel(el), detail: "overlay cut by overflow-hidden ancestor" });
          }
          break;
        }
      }
    }
    for (let i = 0; i < layers.length; i++) {
      for (let j = i + 1; j < layers.length; j++) {
        if (layers[i].contains(layers[j]) || layers[j].contains(layers[i])) continue;
        const nav = [layers[i], layers[j]].find((l) => l.getAttribute("data-qa-layer") === "bottom-nav");
        if (nav) {
          // Content may scroll under the fixed bottom nav, but the nav must stay on top.
          const a = layers[i].getBoundingClientRect(), c = layers[j].getBoundingClientRect();
          const x = (Math.max(a.left, c.left) + Math.min(a.right, c.right)) / 2, y = (Math.max(a.top, c.top) + Math.min(a.bottom, c.bottom)) / 2;
          if (hits(a, c) && !nav.contains(document.elementFromPoint(x, y))) {
            out.push({ kind: "overlap", selector: `${sel(layers[i])} × ${sel(layers[j])}`, detail: "control drawn above the bottom nav" });
          }
          continue;
        }
        if (hits(layers[i].getBoundingClientRect(), layers[j].getBoundingClientRect())) {
          out.push({ kind: "overlap", selector: `${sel(layers[i])} × ${sel(layers[j])}`, detail: "overlay layers intersect" });
        }
      }
    }

    // Header texture must never sit behind header text, and only exists from 1280 px.
    const pageTitle = document.querySelector("main header h1");
    if (W >= 1280 && pageTitle && !Array.from(document.querySelectorAll('[data-qa-layer="header-texture"]')).some(visible)) {
      out.push({ kind: "overlap", selector: "main header", detail: "header texture missing at >= 1280 px" });
    }
    for (const tex of Array.from(document.querySelectorAll('[data-qa-layer="header-texture"]')).filter(visible)) {
      if (W < 1280) out.push({ kind: "overlap", selector: sel(tex), detail: "header texture visible below 1280 px" });
      for (const txt of Array.from(document.querySelectorAll("header h1, header p")).filter(visible)) {
        if (hits(tex.getBoundingClientRect(), txt.getBoundingClientRect())) {
          out.push({ kind: "overlap", selector: `${sel(tex)} × ${sel(txt)}`, detail: "header texture behind text" });
        }
      }
    }

    // Login landscape panel: shown from 1024 px, card stays readable.
    const land = document.querySelector('[data-qa-layer="login-landscape"]');
    const card = document.querySelector('[data-qa-layer="login-card"]');
    // Hierarchy: a card stretched far beyond its content reads as a broken layout.
    for (const card of Array.from(document.querySelectorAll("main section")).filter(visible)) {
      const cs = getComputedStyle(card);
      if (cs.borderTopWidth === "0px" || card.querySelector(".maplibregl-map")) continue;
      const kids = Array.from(card.children).filter(visible);
      if (!kids.length) continue;
      const gap = card.getBoundingClientRect().bottom - parseFloat(cs.paddingBottom) - Math.max(...kids.map((k) => k.getBoundingClientRect().bottom));
      if (gap > 160) out.push({ kind: "space", selector: sel(card), detail: `${Math.round(gap)} px empty below content` });
    }
    // Every multi-series chart names its series.
    for (const chart of Array.from(document.querySelectorAll(".recharts-wrapper")).filter(visible)) {
      const series = chart.querySelectorAll(".recharts-bar, .recharts-line, .recharts-area").length;
      if (series > 1 && !chart.querySelector(".recharts-legend-wrapper")) out.push({ kind: "legend", selector: sel(chart), detail: `${series} series without legend` });
    }
    for (const img of Array.from(document.images).filter(visible)) {
      if (img.complete && img.naturalWidth === 0) out.push({ kind: "clipped", selector: sel(img), detail: `broken image ${img.getAttribute("src")}` });
    }
    if (location.pathname === "/login" && (!land || !card)) {
      out.push({ kind: "overlap", selector: "main", detail: "login landscape/card markers missing" });
    }
    if (land && card) {
      const shown = visible(land);
      if (W >= 1024 && !shown) out.push({ kind: "overlap", selector: sel(land), detail: "landscape hidden at >= 1024 px" });
      if (W < 1024 && shown) out.push({ kind: "overlap", selector: sel(land), detail: "landscape shown below 1024 px" });
      if (W >= 1024 && card.getBoundingClientRect().width < 360) out.push({ kind: "clipped", selector: sel(card), detail: `login card ${Math.round(card.getBoundingClientRect().width)} px < 360` });
      if (shown && hits(land.getBoundingClientRect(), card.getBoundingClientRect())) out.push({ kind: "overlap", selector: `${sel(land)} × ${sel(card)}`, detail: "landscape covers login card" });
    }

    if (W <= 400) {
      for (const el of Array.from(document.querySelectorAll("button, a, input, select, [role=button]")).filter(visible)) {
        if (el.tagName === "A" && el.closest("p, li") && el.closest("p, li")!.textContent!.trim() !== el.textContent!.trim()) continue;
        if ((el as HTMLInputElement).type === "checkbox" || (el as HTMLInputElement).type === "range") continue;
        if (el.closest(".maplibregl-ctrl-attrib")) continue;
        const r = el.getBoundingClientRect();
        if (r.height < 44 || r.width < 44) out.push({ kind: "tap", selector: sel(el), detail: `${Math.round(r.width)}x${Math.round(r.height)} px` });
      }
    }
    return out;
  });
  const seen = new Set<string>();
  return raw
    .filter((f) => !seen.has(f.kind + f.selector) && seen.add(f.kind + f.selector))
    .map((f) => ({ ...meta, ...f, kind: f.kind as Kind }));
}
