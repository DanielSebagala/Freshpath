import { Card } from "@/components/ui/card";

export default function FeaturesSection() {
  return (
    <section id="features" className="py-20 bg-background" data-testid="features-section">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16 animate-fade-in-up">
          <h2 className="text-4xl font-bold mb-6" data-testid="features-title">Three Core Modules</h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto" data-testid="features-description">
            Our integrated system combines AI-powered screening, local vendor connections, and behavioral psychology to create lasting dietary change.
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {/* AIDE Module */}
          <Card className="border border-border rounded-2xl p-8 hover-lift animate-scale-in" style={{animationDelay: '0.2s'}} data-testid="feature-card-aide">
            <div className="w-16 h-16 bg-accent text-accent-foreground rounded-2xl flex items-center justify-center mb-6">
              <i className="fas fa-microscope text-2xl"></i>
            </div>
            <h3 className="text-2xl font-bold mb-2">AIDE</h3>
            <p className="text-xs text-muted-foreground/80 mb-4 italic">Artificial Intelligence Diagnostic Engine</p>
            <p className="text-muted-foreground mb-6">Evidence-based screening engine that identifies potential deficiencies using self-reported symptoms, wearable data, and optional lab results.</p>
            <div className="space-y-2">
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Quick 15-minute screening
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Wearable data integration
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Lab result analysis
              </div>
            </div>
          </Card>
          
          {/* DIVA Module */}
          <Card className="border border-border rounded-2xl p-8 hover-lift animate-scale-in" style={{animationDelay: '0.4s'}} data-testid="feature-card-diva">
            <div className="w-16 h-16 bg-accent text-accent-foreground rounded-2xl flex items-center justify-center mb-6">
              <i className="fas fa-store text-2xl"></i>
            </div>
            <h3 className="text-2xl font-bold mb-2">DIVA</h3>
            <p className="text-xs text-muted-foreground/80 mb-4 italic">Digitally Integrated Vendor Associate</p>
            <p className="text-muted-foreground mb-6">Connects you with local markets and live associates for personalized guidance and substitutions.</p>
            <div className="space-y-2">
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Local market discovery
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Live associate support
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Pickup & delivery options
              </div>
            </div>
          </Card>
          
          {/* GIFTS Module */}
          <Card className="border border-border rounded-2xl p-8 hover-lift animate-scale-in" style={{animationDelay: '0.6s'}} data-testid="feature-card-gifts">
            <div className="w-16 h-16 bg-accent text-accent-foreground rounded-2xl flex items-center justify-center mb-6">
              <i className="fas fa-trophy text-2xl"></i>
            </div>
            <h3 className="text-2xl font-bold mb-2">GIFTS</h3>
            <p className="text-xs text-muted-foreground/80 mb-4 italic">Gamified Incentive For Trained Sustainment</p>
            <p className="text-muted-foreground mb-6">Gamified incentive system with Crumbs rewards, level progression, and social challenges that transform dieting into an engaging game.</p>
            <div className="space-y-2">
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Crumbs reward system
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Level progression
              </div>
              <div className="flex items-center text-sm text-muted-foreground">
                <i className="fas fa-check-circle text-primary mr-2"></i>
                Social competitions
              </div>
            </div>
          </Card>
        </div>
      </div>
    </section>
  );
}
