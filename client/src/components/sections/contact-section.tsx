import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export default function ContactSection() {
  const handleDemoRequest = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath Demo Request&body=Hello Daniel,%0A%0AI would like to request a demo of FreshPath for potential investment consideration.%0A%0APlease let me know your availability.%0A%0ABest regards', '_blank');
  };

  const handleContact = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath Investment Inquiry&body=Hello Daniel,%0A%0AI am interested in learning more about FreshPath and potential investment opportunities.%0A%0APlease reach out to discuss further.%0A%0ABest regards', '_blank');
  };

  return (
    <section className="py-20 gradient-bg text-primary-foreground" data-testid="contact-section">
      <div className="container mx-auto px-6">
        <div className="max-w-4xl mx-auto text-center">
          <div className="animate-fade-in-up mb-12">
            <h2 className="text-4xl font-bold mb-6" data-testid="contact-title">Ready to Transform Nutrition?</h2>
            <p className="text-xl opacity-90 max-w-2xl mx-auto" data-testid="contact-description">
              Join us in revolutionizing how the world approaches personalized nutrition. Request a demo or connect with our team.
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 gap-8 animate-fade-in-up" style={{animationDelay: '0.3s'}}>
            {/* Demo Request */}
            <Card className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 hover-lift border-white/20" data-testid="demo-card">
              <div className="w-16 h-16 bg-white/20 rounded-2xl flex items-center justify-center mx-auto mb-6">
                <i className="fas fa-play text-2xl"></i>
              </div>
              <h3 className="text-2xl font-bold mb-4">Watch Demo</h3>
              <p className="opacity-90 mb-6">See FreshPath in action with our comprehensive product demonstration.</p>
              <Button 
                onClick={handleDemoRequest}
                className="bg-white text-primary px-8 py-3 rounded-lg font-semibold hover:bg-gray-100 transition-colors"
                data-testid="button-watch-demo-cta"
              >
                <i className="fas fa-play mr-2"></i>
                Request Demo
              </Button>
            </Card>
            
            {/* Contact */}
            <Card className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 hover-lift border-white/20" data-testid="contact-card">
              <div className="w-16 h-16 bg-white/20 rounded-2xl flex items-center justify-center mx-auto mb-6">
                <i className="fas fa-envelope text-2xl"></i>
              </div>
              <h3 className="text-2xl font-bold mb-4">Get In Touch</h3>
              <p className="opacity-90 mb-6">Connect directly with our founder to discuss investment opportunities.</p>
              <Button 
                onClick={handleContact}
                className="bg-secondary text-secondary-foreground px-8 py-3 rounded-lg font-semibold hover:bg-secondary/90 transition-colors"
                data-testid="button-contact-daniel"
              >
                <i className="fas fa-paper-plane mr-2"></i>
                Contact Daniel
              </Button>
            </Card>
          </div>
          
          <div className="mt-12 animate-fade-in-up" style={{animationDelay: '0.5s'}}>
            <Card className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 max-w-2xl mx-auto border-white/20" data-testid="contact-info">
              <h3 className="text-xl font-semibold mb-4">Contact Information</h3>
              <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-8">
                <div className="flex items-center space-x-2">
                  <i className="fas fa-envelope"></i>
                  <span>danseba@bu.edu</span>
                </div>
                <div className="flex items-center space-x-2">
                  <i className="fas fa-university"></i>
                  <span>Boston University</span>
                </div>
                <div className="flex items-center space-x-2">
                  <i className="fas fa-code"></i>
                  <span>Computer Science</span>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </div>
    </section>
  );
}
