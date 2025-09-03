import { Card } from "@/components/ui/card";
import AnimatedCounter from "@/components/ui/animated-counter";

export default function VisionSection() {
  return (
    <section className="py-20 bg-background" data-testid="vision-section">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16 animate-fade-in-up">
          <h2 className="text-4xl font-bold mb-6" data-testid="vision-title">Transforming Global Health</h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto" data-testid="vision-description">
            FreshPath's vision extends beyond individual nutrition to creating systemic change in how society approaches dietary health and wellness.
          </p>
        </div>
        
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="animate-fade-in-up" style={{animationDelay: '0.2s'}}>
            <img 
              src="https://images.unsplash.com/photo-1544725176-7c40e5a71c5e?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=800&h=600" 
              alt="Diverse group enjoying healthy lifestyle and nutritious foods" 
              className="rounded-2xl shadow-2xl hover-lift w-full"
              data-testid="vision-image"
            />
          </div>
          
          <div className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
            <div className="space-y-8">
              <div>
                <h3 className="text-2xl font-bold mb-4" data-testid="vision-subtitle">Our Vision</h3>
                <p className="text-lg text-muted-foreground leading-relaxed" data-testid="vision-content">
                  Making personalized nutrition accessible to everyone, regardless of location, income, or technical expertise. We're building the infrastructure for a healthier world.
                </p>
              </div>
              
              <div className="grid grid-cols-2 gap-4" data-testid="impact-stats">
                <Card className="border border-border rounded-xl p-6 text-center">
                  <div className="text-2xl font-bold text-primary mb-2">
                    <AnimatedCounter target={50} suffix="%" className="text-2xl font-bold text-primary" />
                  </div>
                  <div className="text-sm text-muted-foreground">Projected deficiency reduction</div>
                </Card>
                <Card className="border border-border rounded-xl p-6 text-center">
                  <div className="text-2xl font-bold text-primary mb-2">
                    <AnimatedCounter target={10} suffix="M+" className="text-2xl font-bold text-primary" />
                  </div>
                  <div className="text-sm text-muted-foreground">Lives impacted by 2027</div>
                </Card>
              </div>
              
              <div className="bg-gradient-to-r from-primary/10 to-secondary/10 rounded-xl p-6" data-testid="impact-areas">
                <h4 className="font-semibold mb-3 text-primary">Key Impact Areas</h4>
                <ul className="space-y-2 text-sm">
                  <li className="flex items-center">
                    <i className="fas fa-check text-primary mr-2"></i>
                    Rural market digital transformation
                  </li>
                  <li className="flex items-center">
                    <i className="fas fa-check text-primary mr-2"></i>
                    Healthcare cost reduction
                  </li>
                  <li className="flex items-center">
                    <i className="fas fa-check text-primary mr-2"></i>
                    Preventive wellness adoption
                  </li>
                  <li className="flex items-center">
                    <i className="fas fa-check text-primary mr-2"></i>
                    Community health improvement
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
