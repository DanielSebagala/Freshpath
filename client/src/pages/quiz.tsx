import { useState, useEffect } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { useLocation } from "wouter";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import Navigation from "@/components/ui/navigation";
import freshpathIcon from "@assets/freshpath-icon_1756926972860.png";
import { useMutation } from "@tanstack/react-query";
import { apiRequest } from "@/lib/queryClient";

const questions = [
  // Core demographics
  { key: "biological_sex", label: "What is your biological sex?", type: "select", options: ["Female", "Male"] },

  // Diet + intake exposures
  { key: "diet_type", label: "Do you follow a specific diet?", type: "select", options: ["Omnivore","Vegetarian","Vegan","Pescatarian","Other"] },
  { key: "red_meat_frequency", label: "How often do you eat red meat (beef, lamb)?", type: "select", options: ["Never","Rarely","Weekly","Most days"] },
  { key: "oyster_consumption", label: "How often do you eat oysters?", type: "select", options: ["Never","Rarely","Monthly","Weekly"] },
  { key: "phytate_rich_diet", label: "Do you frequently eat high‑phytate foods (bran cereals, large amounts of legumes, unleavened whole grains)?", type: "select", options: ["Never","Occasionally","Daily"] },

  // GI + absorption
  { key: "celiac_or_ibd", label: "Have you ever been told you have celiac disease or inflammatory bowel disease (Crohn's/ulcerative colitis)?", type: "select", options: ["No","Yes"] },
  { key: "chronic_diarrhea", label: "Do you have chronic diarrhea (lasting >4 weeks) or frequent loose stools?", type: "select", options: ["No","Yes"] },
  { key: "bariatric_surgery", label: "Have you had bariatric/weight‑loss surgery?", type: "select", options: ["No","Yes"] },
  { key: "ppi_use", label: "Do you use acid‑reducing medicines (PPI like omeprazole) most days?", type: "select", options: ["No","Yes"] },

  // Inhibitors / beverage patterns
  { key: "tea_with_meals", label: "How often do you drink tea or coffee WITH meals?", type: "select", options: ["Never","Weekly","Daily"] },

  // Blood losses / special states
  { key: "blood_donation_12mo", label: "Have you donated blood in the past 12 months?", type: "select", options: ["No","Yes"] },
  { key: "gi_bleed_history", label: "Have you ever had a GI bleed (e.g., black stools, ulcers, diagnosed bleeding)?", type: "select", options: ["No","Yes"] },

  // Female‑specific
  { key: "pregnancy_status", label: "Are you currently pregnant?", type: "select", options: ["No","Yes"], showIf: (form: any) => form["biological_sex"] === "Female" },
  { key: "postpartum_12mo", label: "Have you been pregnant in the last 12 months (postpartum)?", type: "select", options: ["No","Yes"], showIf: (form: any) => form["biological_sex"] === "Female" },
  { key: "lactation", label: "Are you currently breastfeeding (lactating)?", type: "select", options: ["No","Yes"], showIf: (form: any) => form["biological_sex"] === "Female" },
  { key: "menses_flow", label: "Typical period flow?", type: "select", options: ["None","Light","Normal","Heavy"], showIf: (form: any) => form["biological_sex"] === "Female" },
  { key: "menses_duration_days", label: "How many days does your period usually last?", type: "input", placeholder: "Enter a number (0–10)", showIf: (form: any) => form["biological_sex"] === "Female" },

  // Alcohol
  { key: "alcohol_use", label: "How much alcohol do you usually drink?", type: "select", options: ["None","Rarely","Moderate","Heavy"] },

  // Symptom clusters used by the model
  { key: "physical_or_emotional_discomforts", label: "Do you have any of these symptoms?", type: "multi-select", options: [
    "Fatigue","Brittle nails","Cold hands and feet","Hair loss","Poor wound healing","Skin rash / dermatitis","Loss of taste or smell","Frequent infections"
  ]},
];

export default function Quiz() {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState<Record<string, any>>({});
  const [selectedSymptoms, setSelectedSymptoms] = useState<string[]>([]);
  const [showLoader, setShowLoader] = useState(false);
  const [startRedirect, setStartRedirect] = useState(false);
  const [, setLocation] = useLocation();

  const submitQuizMutation = useMutation({
    mutationFn: (data: { responses: Record<string, any> }) => 
      apiRequest('/api/quiz', {
        method: 'POST',
        body: JSON.stringify(data),
        headers: { 'Content-Type': 'application/json' }
      }),
  });

  const visibleQuestions = questions.filter(q => !q.showIf || q.showIf(form));
  const current = visibleQuestions[step];
  const total = visibleQuestions.length;
  const progress = Math.round(((step + 1) / total) * 100);

  const handleInput = (value: string | string[]) => {
    setForm({ ...form, [current.key]: value });
    if (step < total - 1) {
      setStep(step + 1);
    } else {
      setShowLoader(true);
    }
  };

  const handleBack = () => step > 0 && setStep(step - 1);

  const toggleSymptom = (option: string) => {
    setSelectedSymptoms((prev) =>
      prev.includes(option)
        ? prev.filter((item) => item !== option)
        : [...prev, option]
    );
  };

  const submitSymptoms = () => {
    // Record the multi-select answer
    setForm(prev => ({ ...prev, [current.key]: selectedSymptoms }));

    // If there are more questions, advance step and reset
    if (step < total - 1) {
      setStep(step + 1);
      setSelectedSymptoms([]);
    } else {
      // Start the loader/redirect
      setShowLoader(true);
    }
  };

  useEffect(() => {
    if (showLoader) {
      const finalForm = current?.type === "multi-select" ? 
        { ...form, [current.key]: selectedSymptoms } : form;

      submitQuizMutation.mutate(
        { responses: finalForm },
        {
          onSuccess: (data) => {
            console.log('Quiz submitted successfully:', data);
            localStorage.setItem("freshpath_quiz_results", JSON.stringify(data));
          },
          onError: (error) => {
            console.error("Error submitting quiz:", error);
          }
        }
      );
      
      const timeout = setTimeout(() => setStartRedirect(true), 2500);
      const redirect = setTimeout(() => setLocation("/"), 5000);

      return () => {
        clearTimeout(timeout);
        clearTimeout(redirect);
      };
    }
  }, [showLoader, form, selectedSymptoms, current, submitQuizMutation, setLocation]);

  const renderQuestion = () => {
    if (current.type === "input") {
      return (
        <Input
          type="text"
          placeholder={current.placeholder}
          onKeyDown={(e) =>
            e.key === "Enter" && handleInput((e.target as HTMLInputElement).value)
          }
          className="w-full px-4 py-3 rounded-full border border-primary focus:outline-none focus:ring-2 focus:ring-primary"
          data-testid="input-quiz-answer"
        />
      );
    }
    if (current.type === "select") {
      return (
        <div className="space-y-3">
          {current.options.map((opt) => (
            <Button
              key={opt}
              onClick={() => handleInput(opt)}
              variant="outline"
              className="w-full border-primary text-primary rounded-full py-3 px-6 hover:bg-primary hover:text-primary-foreground transition-all"
              data-testid={`button-option-${opt.toLowerCase().replace(/\s+/g, '-')}`}
            >
              {opt}
            </Button>
          ))}
        </div>
      );
    }
    if (current.type === "multi-select") {
      return (
        <div className="space-y-3">
          {current.options.map((opt) => (
            <Button
              key={opt}
              onClick={() => toggleSymptom(opt)}
              variant={selectedSymptoms.includes(opt) ? "default" : "outline"}
              className={`w-full text-left rounded-full py-3 px-6 transition-all ${
                selectedSymptoms.includes(opt)
                  ? "bg-primary text-primary-foreground"
                  : "border-primary text-primary hover:bg-primary hover:text-primary-foreground"
              }`}
              data-testid={`button-symptom-${opt.toLowerCase().replace(/\s+/g, '-')}`}
            >
              {opt}
            </Button>
          ))}
          <Button
            onClick={submitSymptoms}
            className="w-full mt-4 py-3 rounded-full bg-gradient-to-r from-primary to-primary/80 text-primary-foreground font-semibold"
            data-testid="button-finish-quiz"
          >
            Finish Assessment
          </Button>
        </div>
      );
    }
  };

  if (showLoader) {
    return (
      <motion.div
        initial={{ backgroundColor: "hsl(var(--background))", opacity: 1 }}
        animate={{ backgroundColor: "hsl(var(--background))", opacity: startRedirect ? 0 : 1 }}
        transition={{ duration: 1 }}
        className="min-h-screen flex flex-col items-center justify-center"
      >
        <motion.div
          initial={{ y: 0, opacity: 1 }}
          animate={{ y: startRedirect ? -50 : 0, opacity: startRedirect ? 0 : 1 }}
          transition={{ duration: 1 }}
          className="flex flex-col items-center"
        >
          <motion.div
            className="mb-6"
            animate={{ y: [0, -10, 0] }}
            transition={{ repeat: Infinity, duration: 1.2 }}
          >
            <img src={freshpathIcon} alt="FreshPath Logo" className="w-20 h-20" />
          </motion.div>
          <p className="text-xl font-semibold text-muted-foreground mb-6">
            Mapping your healthiest route...
          </p>
          <div className="relative w-8 h-8">
            {[...Array(8)].map((_, i) => (
              <motion.div
                key={i}
                className="absolute w-1.5 h-1.5 bg-primary rounded-full"
                style={{
                  top: "50%",
                  left: "50%",
                  transformOrigin: "0 -12px",
                  rotate: `${i * 45}deg`,
                }}
                animate={{ rotate: [`${i * 45}deg`, `${i * 45 + 360}deg`] }}
                transition={{ repeat: Infinity, duration: 3, ease: "linear" }}
              />
            ))}
          </div>
        </motion.div>
      </motion.div>
    );
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navigation />
      <div className="min-h-screen bg-gradient-to-b from-accent to-background flex flex-col justify-between items-center px-6 pt-10 pb-6">
        <div className="w-full max-w-md text-center space-y-6">
          <p className="uppercase text-xs tracking-wide text-muted-foreground">Micronutrient Assessment</p>
          <h1 className="text-2xl font-bold text-foreground" data-testid="quiz-question-title">
            {current?.label}
          </h1>
          <AnimatePresence mode="wait">
            <motion.div
              key={current?.key}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
              className="w-full"
              data-testid="quiz-question-container"
            >
              {renderQuestion()}
            </motion.div>
          </AnimatePresence>
          {step > 0 && (
            <Button
              variant="ghost"
              onClick={handleBack}
              className="text-sm text-muted-foreground hover:text-foreground"
              data-testid="button-back"
            >
              ← Back
            </Button>
          )}
        </div>
        <div className="w-full max-w-md">
          <Progress 
            value={progress} 
            className="h-2 rounded-full" 
            data-testid="quiz-progress"
          />
          <p className="text-center text-sm text-muted-foreground mt-2">
            {step + 1} of {total}
          </p>
        </div>
      </div>
    </div>
  );
}