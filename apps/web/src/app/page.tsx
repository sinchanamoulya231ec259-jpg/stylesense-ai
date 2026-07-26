import { FeatureHighlights } from "@/components/marketing/FeatureHighlights";
import { Hero } from "@/components/marketing/Hero";
import { HowItWorks } from "@/components/marketing/HowItWorks";

export default function Home() {
  return (
    <>
      <Hero />
      <HowItWorks />
      <FeatureHighlights />
    </>
  );
}
