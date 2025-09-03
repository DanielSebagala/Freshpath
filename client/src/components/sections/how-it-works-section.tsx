export default function HowItWorksSection() {
  return (
    <section className="py-20 bg-muted" data-testid="how-it-works-section">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16 animate-fade-in-up">
          <h2 className="text-4xl font-bold mb-6" data-testid="how-it-works-title">How FreshPath Works</h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto" data-testid="how-it-works-description">
            A seamless three-step process that turns nutritional science into actionable, personalized food plans.
          </p>
        </div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {/* Step 1 */}
          <div className="text-center animate-fade-in-up" style={{animationDelay: '0.2s'}} data-testid="step-1">
            <div className="relative mb-8">
              <div className="w-20 h-20 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                1
              </div>
              <img 
                src="https://images.unsplash.com/photo-1559757175-0eb30cd8c063?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=400&h=300" 
                alt="Health assessment interface on tablet" 
                className="rounded-xl shadow-lg w-full" 
              />
            </div>
            <h3 className="text-xl font-bold mb-4">Identify Gaps & Goals</h3>
            <p className="text-muted-foreground">Quick 15-minute screening identifies potential deficiencies. Optional lab results and wearable data enhance accuracy.</p>
          </div>
          
          {/* Step 2 */}
          <div className="text-center animate-fade-in-up" style={{animationDelay: '0.4s'}} data-testid="step-2">
            <div className="relative mb-8">
              <div className="w-20 h-20 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                2
              </div>
              <img 
                src="https://images.unsplash.com/photo-1488459716781-31db52582fe9?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=400&h=300" 
                alt="Fresh produce market with local vendors" 
                className="rounded-xl shadow-lg w-full" 
              />
            </div>
            <h3 className="text-xl font-bold mb-4">Generate Personalized Plan</h3>
            <p className="text-muted-foreground">AI creates lifestyle and budget-fit recommendations, easily converted to pickup/delivery cart from local markets.</p>
          </div>
          
          {/* Step 3 */}
          <div className="text-center animate-fade-in-up" style={{animationDelay: '0.6s'}} data-testid="step-3">
            <div className="relative mb-8">
              <div className="w-20 h-20 bg-primary text-primary-foreground rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                3
              </div>
              <img 
                src="https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=400&h=300" 
                alt="Person celebrating health and wellness achievements" 
                className="rounded-xl shadow-lg w-full" 
              />
            </div>
            <h3 className="text-xl font-bold mb-4">Stay Motivated & Rewarded</h3>
            <p className="text-muted-foreground">Earn Crumbs, level up, compete with friends, and get live associate support for questions and substitutions.</p>
          </div>
        </div>
      </div>
    </section>
  );
}
