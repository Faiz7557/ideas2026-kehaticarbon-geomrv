import { Suspense } from "react";
import { WellDetail } from "./well-detail";

async function Detail({ params }: { params: Promise<{ wellId: string }> }) {
  const { wellId } = await params;
  return <WellDetail wellId={wellId} />;
}

export default function WellPage({ params }: PageProps<"/ledger/[wellId]">) {
  return (
    <Suspense fallback={<div className="h-96 animate-pulse rounded-[14px] bg-rail" aria-busy="true" />}>
      <Detail params={params} />
    </Suspense>
  );
}
