import freshpathLogo from "@assets/freshpath-icon_1756867550411.png";

export default function Footer() {
  const handleAideScreening = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath AIDE Screening Module Inquiry&body=Hello Daniel,%0A%0AI am interested in learning more about the AIDE Screening module of FreshPath. Could you please provide more details about its features and capabilities?%0A%0AThank you,%0A%0ABest regards', '_blank');
  };

  const handleDivaMarketplace = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath DIVA Marketplace Module Inquiry&body=Hello Daniel,%0A%0AI am interested in learning more about the DIVA Marketplace module of FreshPath. Could you please provide more details about its features and capabilities?%0A%0AThank you,%0A%0ABest regards', '_blank');
  };

  const handleGiftsRewards = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath GIFTS Rewards Module Inquiry&body=Hello Daniel,%0A%0AI am interested in learning more about the GIFTS Rewards module of FreshPath. Could you please provide more details about its features and capabilities?%0A%0AThank you,%0A%0ABest regards', '_blank');
  };

  const handleBetaAccess = () => {
    window.open('mailto:danseba@bu.edu?subject=FreshPath Beta Access Request&body=Hello Daniel,%0A%0AI would like to request beta access to FreshPath. Please let me know about availability and next steps.%0A%0AThank you,%0A%0ABest regards', '_blank');
  };

  return (
    <footer className="bg-card border-t border-border py-12" data-testid="footer">
      <div className="container mx-auto px-6">
        <div className="grid md:grid-cols-3 gap-8">
          <div data-testid="footer-brand">
            <div className="flex items-center space-x-3 mb-4">
              <div className="w-8 h-8 flex items-center justify-center">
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
              <li><button onClick={handleAideScreening} className="hover:text-primary transition-colors text-left" data-testid="button-aide-screening">AIDE Screening</button></li>
              <li><button onClick={handleDivaMarketplace} className="hover:text-primary transition-colors text-left" data-testid="button-diva-marketplace">DIVA Marketplace</button></li>
              <li><button onClick={handleGiftsRewards} className="hover:text-primary transition-colors text-left" data-testid="button-gifts-rewards">GIFTS Rewards</button></li>
              <li><button onClick={handleBetaAccess} className="hover:text-primary transition-colors text-left" data-testid="button-beta-access">Beta Access</button></li>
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
