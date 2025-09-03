import freshpathLogo from "@assets/freshpath-icon_1756867550411.png";

export default function Footer() {
  return (
    <footer className="bg-card border-t border-border py-12" data-testid="footer">
      <div className="container mx-auto px-6">
        <div className="grid md:grid-cols-3 gap-8">
          <div data-testid="footer-brand">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-8 h-8 bg-primary rounded-lg flex items-center justify-center p-1">
                <img 
                  src={freshpathLogo} 
                  alt="FreshPath Logo" 
                  className="w-full h-full object-contain"
                />
              </div>
              <span className="text-xl font-bold text-gradient">FreshPath</span>
            </div>
            <p className="text-muted-foreground text-sm leading-relaxed">
              Your Personal Food GPS. Transforming nutritional deficiencies into personalized, sustainable dietary habits.
            </p>
          </div>
          
          <div data-testid="footer-product">
            <h4 className="font-semibold mb-4">Product</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li><button className="hover:text-primary transition-colors text-left">AIDE Screening</button></li>
              <li><button className="hover:text-primary transition-colors text-left">DIVA Marketplace</button></li>
              <li><button className="hover:text-primary transition-colors text-left">GIFTS Rewards</button></li>
              <li><button className="hover:text-primary transition-colors text-left">Beta Access</button></li>
            </ul>
          </div>
          
          <div data-testid="footer-company">
            <h4 className="font-semibold mb-4">Company</h4>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li><button className="hover:text-primary transition-colors text-left">About</button></li>
              <li><button className="hover:text-primary transition-colors text-left">Privacy Policy</button></li>
              <li><button className="hover:text-primary transition-colors text-left">Terms of Service</button></li>
              <li><button className="hover:text-primary transition-colors text-left">Contact</button></li>
            </ul>
          </div>
        </div>
        
        <div className="border-t border-border mt-8 pt-8 text-center" data-testid="footer-legal">
          <p className="text-xs text-muted-foreground mb-4">
            <strong>Medical Disclaimer:</strong> FreshPath is wellness software and does not provide official medical diagnoses. We treat personal data with care and align processes with relevant privacy regulations. Always consult with healthcare professionals for medical advice.
          </p>
          <p className="text-sm text-muted-foreground">
            © 2025 FreshPath. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
}
