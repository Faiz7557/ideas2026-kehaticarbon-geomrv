import { Suspense } from "react";
import type { Metadata } from "next";
import { LoginForm } from "./login-form";

export const metadata: Metadata = { title: "Masuk" };

export default function LoginPage() {
  return (
    <main className="grid min-h-dvh place-items-center px-4 py-10">
      <div className="w-full max-w-[400px] rounded-[14px] border border-line bg-panel p-6 shadow-[var(--shadow)]">
        <div className="mb-5">
          <div className="text-[15px] font-[650] text-ink">KehatiCarbon GeoMRV</div>
          <p className="text-[13px] leading-5 text-ink-3">
            Pilih lokasi well pad setelah karbon, biodiversitas, dan izin dihitung dalam Rupiah.
          </p>
        </div>
        <Suspense fallback={<div className="h-64" aria-busy="true" />}>
          <LoginForm />
        </Suspense>
      </div>
    </main>
  );
}
