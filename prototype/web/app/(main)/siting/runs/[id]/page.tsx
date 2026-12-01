import { Suspense } from "react";
import type { Metadata } from "next";
import { SitingView } from "../../siting-view";

export const metadata: Metadata = { title: "Hasil Smart Siting" };

async function Run({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <SitingView initialRunId={id} />;
}

// URL params are request-time data: read them inside Suspense (Next 16 instant navigation).
export default function SitingRunPage({ params }: PageProps<"/siting/runs/[id]">) {
  return (
    <Suspense fallback={<div className="h-[640px] animate-pulse rounded-[14px] bg-rail" aria-busy="true" />}>
      <Run params={params} />
    </Suspense>
  );
}
