import { Card } from "@/components/ui/card";

export default function FounderSection() {
  return (
    <section id="founder" className="py-20 bg-muted" data-testid="founder-section">
      <div className="container mx-auto px-6">
        <div className="max-w-4xl mx-auto">
          <div className="grid lg:grid-cols-3 gap-12 items-center">
            <div className="lg:col-span-1 text-center animate-fade-in-up" data-testid="founder-photo">
              <img 
                src="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=400&h=400" 
                alt="Daniel Sebagala-Sengendo, Founder of FreshPath" 
                className="w-48 h-48 rounded-full mx-auto mb-6 shadow-lg object-cover" 
              />
              <div className="text-center">
                <h3 className="text-2xl font-bold mb-2" data-testid="founder-name">Daniel Sebagala-Sengendo</h3>
                <p className="text-primary font-medium mb-2">Founder & CEO</p>
                <p className="text-muted-foreground text-sm">Boston University</p>
                <p className="text-muted-foreground text-sm">Computer Science</p>
              </div>
            </div>
            
            <div className="lg:col-span-2 animate-fade-in-up" style={{animationDelay: '0.3s'}}>
              <h2 className="text-3xl font-bold mb-6" data-testid="founder-section-title">Visionary Leadership</h2>
              <p className="text-lg text-muted-foreground mb-6 leading-relaxed" data-testid="founder-bio">
                At just 18 years old, Daniel is an AI healthcare visionary and Boston University Computer Science student with a proven track record in healthcare accessibility projects. His unique perspective combines technical expertise with deep understanding of behavioral psychology.
              </p>
              
              <div className="grid md:grid-cols-2 gap-6" data-testid="founder-credentials">
                <Card className="border border-border rounded-xl p-6">
                  <h4 className="font-semibold mb-3 flex items-center">
                    <i className="fas fa-brain text-primary mr-2"></i>
                    AI Healthcare Focus
                  </h4>
                  <p className="text-sm text-muted-foreground">Specialized in applying artificial intelligence to solve complex healthcare accessibility challenges.</p>
                </Card>
                <Card className="border border-border rounded-xl p-6">
                  <h4 className="font-semibold mb-3 flex items-center">
                    <i className="fas fa-rocket text-primary mr-2"></i>
                    Proven Track Record
                  </h4>
                  <p className="text-sm text-muted-foreground">Previous experience building successful healthcare accessibility projects and platforms.</p>
                </Card>
              </div>
              
              <div className="mt-8 p-6 bg-primary/5 border-l-4 border-primary rounded-lg" data-testid="founder-vision-quote">
                <p className="text-lg italic text-foreground">
                  "In just a few short years, people will start physically feeling the benefits of FreshPath, enough to overlook any friction. FreshPath will become a staple in dieting culture, making health finally habitual and accessible."
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
