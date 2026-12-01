/** Page title is a question; the first section is a generated headline sentence (Design Brief §2).
 *  From 1280 px a contour texture (Copernicus DEM, spec 2026-12-01-nuansa-kontur §5.4) fills a second
 *  grid column, so it can never sit behind the text. */
export function PageHeader({ question, headline }: { question: string; headline?: React.ReactNode }) {
  return (
    <header className="mb-5 xl:grid xl:grid-cols-[minmax(0,72ch)_1fr] xl:gap-6">
      <div className="min-w-0">
        <h1 className="text-[24px] font-[650] leading-8 text-ink">{question}</h1>
        {headline && <p className="mt-2 max-w-[72ch] text-[19px] font-medium leading-7 text-ink-2">{headline}</p>}
      </div>
      <div aria-hidden="true" data-qa-layer="header-texture" className="kontur-texture hidden min-h-16 xl:block" />
    </header>
  );
}
