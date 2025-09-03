import { Card } from "@/components/ui/card";

export default function ProblemSection() {
  return (
    <section id="problem" className="py-20 bg-background" data-testid="problem-section">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16 animate-fade-in-up">
          <h2 className="text-4xl font-bold mb-6" data-testid="problem-title">The Global Nutrition Crisis</h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto" data-testid="problem-description">
            Despite abundant food access, billions suffer from nutritional deficiencies while traditional diet plans continue to fail at alarming rates.
          </p>
        </div>
        
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="animate-fade-in-up" style={{animationDelay: '0.2s'}}>
            <img 
              src="https://images.unsplash.com/photo-1559757148-5c350d0d3c56?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=800&h=600" 
              alt="Health statistics and nutrition data visualization" 
              className="rounded-xl shadow-lg w-full"
              data-testid="problem-image"
            />
          </div>
          <div className="animate-fade-in-up" style={{animationDelay: '0.4s'}}>
            <div className="space-y-6">
              <Card className="border border-border rounded-xl p-6 hover-lift" data-testid="problem-card-deficiencies">
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-red-100 text-red-600 rounded-lg flex items-center justify-center dark:bg-red-900/20 dark:text-red-400">
                    <i className="fas fa-exclamation-triangle text-xl"></i>
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg mb-2">Widespread Deficiencies</h3>
                    <p className="text-muted-foreground">WHO estimates 2 billion people suffer from at least one nutrient deficiency, including iron, vitamin D, and B12.</p>
                  </div>
                </div>
              </Card>
              
              <Card className="border border-border rounded-xl p-6 hover-lift" data-testid="problem-card-adherence">
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-orange-100 text-orange-600 rounded-lg flex items-center justify-center dark:bg-orange-900/20 dark:text-orange-400">
                    <i className="fas fa-chart-line-down text-xl"></i>
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg mb-2">Poor Adherence</h3>
                    <p className="text-muted-foreground">85% of diet plans fail due to lack of personalization, support, and meaningful reinforcement systems.</p>
                  </div>
                </div>
              </Card>
              
              <Card className="border border-border rounded-xl p-6 hover-lift" data-testid="problem-card-access">
                <div className="flex items-start space-x-4">
                  <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-lg flex items-center justify-center dark:bg-blue-900/20 dark:text-blue-400">
                    <i className="fas fa-lock text-xl"></i>
                  </div>
                  <div>
                    <h3 className="font-semibold text-lg mb-2">Limited Access</h3>
                    <p className="text-muted-foreground">Quality nutritional guidance is locked behind expensive labs, insurance requirements, and time-consuming appointments.</p>
                  </div>
                </div>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
