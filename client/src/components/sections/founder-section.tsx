import { Card } from "@/components/ui/card";
import danielPhoto from "@assets/daniel-photo.jpg";

import Screenshot_2025_09_03_at_2_06_43_AM from "@assets/Screenshot 2025-09-03 at 2.06.43 AM.jpg";

export default function FounderSection() {
  return (
    <section id="founder" className="py-20 bg-muted" data-testid="founder-section">
      <div className="container mx-auto px-6">
        <div className="max-w-4xl mx-auto">
          <div className="grid lg:grid-cols-3 gap-12 items-center">
            <div className="lg:col-span-1 text-center animate-fade-in-up" data-testid="founder-photo">
              <img 
                src={Screenshot_2025_09_03_at_2_06_43_AM} 
                alt="Daniel Sebagala-Sengendo, Founder of FreshPath" 
                className="w-48 h-48 rounded-full mx-auto mb-6 shadow-lg object-cover ml-[196px] mr-[196px]" 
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
