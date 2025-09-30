import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { ThemeToggle } from "@/components/theme-toggle";
import { Link } from "wouter";
import freshpathLogo from "@assets/freshpath-icon_1756867550411.png";

export default function Navigation() {
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 100);
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const scrollToSection = (sectionId: string) => {
    const element = document.getElementById(sectionId);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
      // If section doesn't exist on current page, navigate to home first
      window.location.href = `/#${sectionId}`;
    }
    setIsMobileMenuOpen(false);
  };

  const handleDemoRequest = () => {
    // TODO: Implement demo request functionality
    window.open('mailto:danseba@bu.edu?subject=FreshPath Demo Request', '_blank');
  };

  return (
    <nav className={`fixed top-0 w-full z-50 transition-all duration-300 ${
      isScrolled ? 'nav-blur shadow-lg' : 'bg-transparent'
    }`} data-testid="navigation">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          <Link href="/">
            <button className="flex items-center space-x-3 hover:opacity-80 transition-opacity" data-testid="logo">
              <div className="w-10 h-10 flex items-center justify-center">
                <img 
                  src={freshpathLogo} 
                  alt="FreshPath Logo" 
                  className="w-full h-full object-contain"
                />
              </div>
              <span className="text-2xl font-bold text-gradient">FreshPath</span>
            </button>
          </Link>
          
          <div className="hidden md:flex items-center space-x-8">
            <button 
              onClick={() => scrollToSection('problem')}
              className="text-muted-foreground hover:text-primary transition-colors"
              data-testid="nav-link-problem"
            >
              Problem
            </button>
            <button 
              onClick={() => scrollToSection('solution')}
              className="text-muted-foreground hover:text-primary transition-colors"
              data-testid="nav-link-solution"
            >
              Solution
            </button>
            <button 
              onClick={() => scrollToSection('features')}
              className="text-muted-foreground hover:text-primary transition-colors"
              data-testid="nav-link-features"
            >
              Features
            </button>
            <button 
              onClick={() => scrollToSection('business')}
              className="text-muted-foreground hover:text-primary transition-colors"
              data-testid="nav-link-business"
            >
              Business
            </button>
            <button 
              onClick={() => scrollToSection('founder')}
              className="text-muted-foreground hover:text-primary transition-colors"
              data-testid="nav-link-founder"
            >
              Founder
            </button>
            <Button 
              onClick={handleDemoRequest}
              className="bg-primary text-primary-foreground hover:bg-primary/90"
              data-testid="button-demo-request"
            >
              Request Demo
            </Button>
            <ThemeToggle />
          </div>
          
          <button 
            className="md:hidden text-primary"
            onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
            data-testid="button-mobile-menu"
          >
            <i className="fas fa-bars text-xl"></i>
          </button>
        </div>
        
        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="md:hidden mt-4 pb-4 border-t border-border">
            <div className="flex flex-col space-y-4 mt-4">
              <button 
                onClick={() => scrollToSection('problem')}
                className="text-left text-muted-foreground hover:text-primary transition-colors"
                data-testid="mobile-nav-link-problem"
              >
                Problem
              </button>
              <button 
                onClick={() => scrollToSection('solution')}
                className="text-left text-muted-foreground hover:text-primary transition-colors"
                data-testid="mobile-nav-link-solution"
              >
                Solution
              </button>
              <button 
                onClick={() => scrollToSection('features')}
                className="text-left text-muted-foreground hover:text-primary transition-colors"
                data-testid="mobile-nav-link-features"
              >
                Features
              </button>
              <button 
                onClick={() => scrollToSection('business')}
                className="text-left text-muted-foreground hover:text-primary transition-colors"
                data-testid="mobile-nav-link-business"
              >
                Business
              </button>
              <button 
                onClick={() => scrollToSection('founder')}
                className="text-left text-muted-foreground hover:text-primary transition-colors"
                data-testid="mobile-nav-link-founder"
              >
                Founder
              </button>
              <Button 
                onClick={handleDemoRequest}
                className="bg-primary text-primary-foreground hover:bg-primary/90 w-full mt-4"
                data-testid="mobile-button-demo-request"
              >
                Request Demo
              </Button>
              <div className="flex justify-center mt-4">
                <ThemeToggle />
              </div>
            </div>
          </div>
        )}
      </div>
    </nav>
  );
}
