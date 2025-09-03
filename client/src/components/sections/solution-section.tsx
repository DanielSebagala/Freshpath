export default function SolutionSection() {
  return (
    <section id="solution" className="py-20 bg-muted" data-testid="solution-section">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16 animate-fade-in-up">
          <h2 className="text-4xl font-bold mb-6" data-testid="solution-title">Meet FreshPath: Personalized Nutrition That Actually Works</h2>
          <p className="text-xl text-muted-foreground max-w-4xl mx-auto" data-testid="solution-description">
            We identify your unique nutrient gaps, generate lifestyle-fit plans, connect you with local markets, and make adherence rewarding through psychology-driven gamification.
          </p>
        </div>
        
        <div className="grid lg:grid-cols-2 gap-12 items-center mb-16">
          <div className="animate-fade-in-up" style={{animationDelay: '0.2s'}}>
            <h3 className="text-2xl font-bold mb-6" data-testid="solution-subtitle">It's not about the diet—it's everything surrounding it</h3>
            <div className="space-y-4" data-testid="solution-features">
              <div className="flex items-center space-x-3">
                <div className="w-6 h-6 bg-primary rounded-full flex items-center justify-center">
                  <i className="fas fa-check text-primary-foreground text-xs"></i>
                </div>
                <span className="text-lg">Evidence-based deficiency screening</span>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-6 h-6 bg-primary rounded-full flex items-center justify-center">
                  <i className="fas fa-check text-primary-foreground text-xs"></i>
                </div>
                <span className="text-lg">Local market integration with live support</span>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-6 h-6 bg-primary rounded-full flex items-center justify-center">
                  <i className="fas fa-check text-primary-foreground text-xs"></i>
                </div>
                <span className="text-lg">Gamified rewards system (Crumbs & levels)</span>
              </div>
              <div className="flex items-center space-x-3">
                <div className="w-6 h-6 bg-primary rounded-full flex items-center justify-center">
                  <i className="fas fa-check text-primary-foreground text-xs"></i>
                </div>
                <span className="text-lg">Social challenges and accountability</span>
              </div>
            </div>
            <div className="mt-8">
              <blockquote className="text-lg italic text-muted-foreground border-l-4 border-primary pl-6" data-testid="solution-quote">
                "Users will feel seen—and eventually begin to see dieting as a game they get rewarded for playing."
              </blockquote>
            </div>
          </div>
          <div className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
            <img 
              src="https://images.unsplash.com/photo-1512941937669-90a1b58e7e9c?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=800&h=600" 
              alt="Modern app interface showing nutrition tracking" 
              className="rounded-2xl shadow-2xl hover-lift w-full"
              data-testid="solution-image"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
