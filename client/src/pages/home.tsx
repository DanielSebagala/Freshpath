import { useEffect } from "react";
import Navigation from "@/components/ui/navigation";
import HeroSection from "@/components/sections/hero-section";
import ProblemSection from "@/components/sections/problem-section";
import SolutionSection from "@/components/sections/solution-section";
import FeaturesSection from "@/components/sections/features-section";
import HowItWorksSection from "@/components/sections/how-it-works-section";
import BusinessSection from "@/components/sections/business-section";
import FounderSection from "@/components/sections/founder-section";
import VisionSection from "@/components/sections/vision-section";
import ContactSection from "@/components/sections/contact-section";
import Footer from "@/components/ui/footer";

export default function Home() {
  useEffect(() => {
    // Handle hash navigation when page loads
    const hash = window.location.hash.replace('#', '');
    if (hash) {
      setTimeout(() => {
        const element = document.getElementById(hash);
        if (element) {
          element.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }, 100);
    }
  }, []);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navigation />
      <HeroSection />
      <ProblemSection />
      <SolutionSection />
      <FeaturesSection />
      <HowItWorksSection />
      <BusinessSection />
      <FounderSection />
      <VisionSection />
      <ContactSection />
      <Footer />
    </div>
  );
}
