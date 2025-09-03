import { Card } from "@/components/ui/card";
import AnimatedCounter from "@/components/ui/animated-counter";

export default function BusinessSection() {
  return (
    <section id="business" className="py-20 bg-background" data-testid="business-section">
      <div className="container mx-auto px-6">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="animate-fade-in-up" style={{animationDelay: '0.2s'}}>
            <h2 className="text-4xl font-bold mb-6" data-testid="business-title">Market Opportunity</h2>
            <p className="text-xl text-muted-foreground mb-8 leading-relaxed" data-testid="business-description">
              In the age of Ozempic, dopamine, and instant gratification, people crave minimal effort for maximum return. FreshPath taps into human psychology to transform short-term novelty into lasting behavioral change.
            </p>
            
            <div className="grid grid-cols-2 gap-6 mb-8" data-testid="market-stats">
              <Card className="border border-border rounded-xl p-6 text-center">
                <div className="text-3xl font-bold text-primary mb-2">
                  <AnimatedCounter target={77} suffix="%" className="text-3xl font-bold text-primary" />
                </div>
                <div className="text-sm text-muted-foreground">Americans wish for a better diet</div>
              </Card>
              <Card className="border border-border rounded-xl p-6 text-center">
                <div className="text-3xl font-bold text-primary mb-2">
                  <AnimatedCounter target={12} suffix="%" className="text-3xl font-bold text-primary" />
                </div>
                <div className="text-sm text-muted-foreground">Annual growth rate</div>
              </Card>
            </div>
            
            <div className="space-y-4" data-testid="revenue-streams">
              <h3 className="text-xl font-semibold">Revenue Streams</h3>
              <div className="flex items-center space-x-3">
                <i className="fas fa-crown text-primary"></i>
                <span>Subscription tiers (Starter/Family)</span>
              </div>
              <div className="flex items-center space-x-3">
                <i className="fas fa-shopping-cart text-primary"></i>
                <span>Marketplace take-rate on orders</span>
              </div>
              <div className="flex items-center space-x-3">
                <i className="fas fa-handshake text-primary"></i>
                <span>Partner integration fees</span>
              </div>
            </div>
          </div>
          
          <div className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
            <img 
              src="https://images.unsplash.com/photo-1460925895917-afdab827c52f?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=800&h=600" 
              alt="Business analytics dashboard showing growth metrics" 
              className="rounded-2xl shadow-2xl hover-lift w-full"
              data-testid="business-image"
            />
            
            <div className="mt-8 grid grid-cols-2 gap-4" data-testid="market-wedges">
              <Card className="border border-border rounded-xl p-4 text-center">
                <div className="text-2xl font-bold text-primary mb-1">Campus</div>
                <div className="text-sm text-muted-foreground">Initial wedge market</div>
              </Card>
              <Card className="border border-border rounded-xl p-4 text-center">
                <div className="text-2xl font-bold text-secondary mb-1">College</div>
                <div className="text-sm text-muted-foreground">Students & diet adherence</div>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
