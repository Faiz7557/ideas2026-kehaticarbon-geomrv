import type { Metadata } from "next";
import { SitingView } from "./siting-view";

export const metadata: Metadata = { title: "Smart Siting" };

export default function SitingPage() {
  return <SitingView />;
}
