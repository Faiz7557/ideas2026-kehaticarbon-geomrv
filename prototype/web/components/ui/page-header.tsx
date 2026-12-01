/** Page title is a question; the first section is a generated headline sentence (Design Brief §2). */
export function PageHeader({ question, headline }: { question: string; headline?: React.ReactNode }) {
  return (
    <header className="mb-5">
      <h1 className="text-[24px] font-[650] leading-8 text-ink">{question}</h1>
      {headline && <p className="mt-2 max-w-[72ch] text-[19px] font-medium leading-7 text-ink-2">{headline}</p>}
    </header>
  );
}
