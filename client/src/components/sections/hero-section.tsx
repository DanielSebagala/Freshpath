import { Button } from "@/components/ui/button";
import AnimatedCounter from "@/components/ui/animated-counter";

export default function HeroSection() {
  const handleWatchDemo = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath Demo Request', '_blank');
  };

  const handleBetaAccess = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath Beta Access Request', '_blank');
  };

  return (
    <section className="relative overflow-hidden pt-24 pb-20 bg-gradient-to-br from-accent to-background" data-testid="hero-section">
      <div className="absolute inset-0 blob-bg"></div>
      <div className="container mx-auto px-6 relative z-10">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="animate-fade-in-up">
            <div className="inline-flex items-center space-x-2 bg-primary/10 text-primary px-4 py-2 rounded-full text-sm font-medium mb-6" data-testid="beta-badge">
              <i className="fas fa-rocket"></i>
              <span>Now in Beta • Join Early Access</span>
            </div>
            <h1 className="text-5xl lg:text-6xl font-bold leading-tight mb-6" data-testid="hero-title">
              Your Personal <span className="text-gradient">Food GPS</span>
            </h1>
            <p className="text-xl text-muted-foreground mb-8 leading-relaxed" data-testid="hero-description">
              Transform nutritional deficiencies into personalized food plans with local market connections and gamified adherence. Making healthy eating finally stick.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 mb-12">
              <Button 
                onClick={handleWatchDemo}
                className="bg-primary text-primary-foreground px-8 py-4 rounded-lg font-semibold text-lg hover:bg-primary/90 transition-all hover:scale-105"
                data-testid="button-watch-demo"
              >
                <i className="fas fa-play mr-2"></i>
                Watch Demo
              </Button>
              <Button 
                onClick={handleBetaAccess}
                variant="outline"
                className="border-2 border-primary text-primary px-8 py-4 rounded-lg font-semibold text-lg hover:bg-primary hover:text-primary-foreground transition-all"
                data-testid="button-beta-access"
              >
                Request Beta Access
              </Button>
            </div>
            <div className="grid grid-cols-3 gap-8" data-testid="hero-stats">
              <div className="text-center">
                <div className="text-3xl font-bold text-primary">
                  <AnimatedCounter target={2} suffix="B" className="text-3xl font-bold text-primary" />
                </div>
                <div className="text-sm text-muted-foreground">People with deficiencies</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-primary">
                  <AnimatedCounter target={85} suffix="%" className="text-3xl font-bold text-primary" />
                </div>
                <div className="text-sm text-muted-foreground">Diet plan failure rate</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold text-primary">
                  <AnimatedCounter target={3} className="text-3xl font-bold text-primary" />
                </div>
                <div className="text-sm text-muted-foreground">Core solution modules</div>
              </div>
            </div>
          </div>
          <div className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
            <img 
              src="https://images.unsplash.com/photo-1512621776951-a57141f2eefd?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=800&h=600" 
              alt="Colorful healthy food spread" 
              className="rounded-2xl shadow-2xl hover-lift w-full"
              data-testid="hero-image"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
