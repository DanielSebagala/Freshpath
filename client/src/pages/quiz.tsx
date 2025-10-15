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
  {
    "key": "firstName",
    "label": "What is your first name?",
    "type": "input",
    "placeholder": "Enter your first name"
  },
  {
    "key": "lastName",
    "label": "What is your last name?",
    "type": "input",
    "placeholder": "Enter your last name"
  },
  {
    "key": "age",
    "label": "What is your age?",
    "type": "select",
    "options": [
      "<18",
      "18–24",
      "25–34",
      "35–44",
      "45–54",
      "55–64",
      "65+"
    ]
  },
  {
    "key": "race_ethnicity",
    "label": "What is your race/ethnicity?",
    "type": "select",
    "options": [
      "White",
      "Black or African American",
      "Asian",
      "Hispanic or Latino",
      "Native American",
      "Pacific Islander",
      "Other"
    ]
  },
  {
    "key": "biological_sex",
    "label": "What is your biological sex?",
    "type": "select",
    "options": [
      "Female",
      "Male",
      "Intersex",
      "Prefer not to say"
    ]
  },
  {
    "key": "height",
    "label": "What is your height?",
    "type": "custom",
    "component": "heightInput"
  },
  {
    "key": "weight_status",
    "label": "What is your weight range?",
    "type": "select",
    "options": [
      "Under 100 lbs",
      "100–124 lbs",
      "125–149 lbs",
      "150–174 lbs",
      "175–199 lbs",
      "200–224 lbs",
      "225–249 lbs",
      "250+ lbs"
    ]
  },
  {
    "key": "region",
    "label": "Which region do you live in?",
    "type": "select",
    "options": [
      "North America",
      "South America",
      "Europe",
      "Asia",
      "Africa",
      "Australia",
      "Other"
    ]
  },
  {
    "key": "goal",
    "label": "What is your main goal with this app?",
    "type": "select",
    "options": [
      "Longer Life",
      "Healthier Life",
      "Weight Loss",
      "Physique Shift"
    ]
  },
  {
    "key": "diet_type",
    "label": "Do you follow any specific diet?",
    "type": "select",
    "options": [
      "None",
      "Vegetarian",
      "Vegan",
      "Pescatarian",
      "Low-carb",
      "Keto",
      "High-protein",
      "Other"
    ]
  },
  {
    "key": "red_meat_frequency",
    "label": "How often do you eat red meat?",
    "type": "select",
    "showIf": (form: any) => !['Vegan', 'Vegetarian'].includes(form.diet_type),
    "options": [
      "Never",
      "Rarely",
      "Weekly",
      "Several times per week",
      "Daily"
    ]
  },
  {
    "key": "oyster_consumption",
    "label": "How often do you eat oysters?",
    "type": "select",
    "showIf": (form: any) => form.diet_type !== 'Vegan',
    "options": [
      "Never",
      "Rarely",
      "Monthly",
      "Weekly",
      "Several times per week"
    ]
  },
  {
    "key": "phytate_rich_diet",
    "label": "How often do you eat high‑phytate foods (whole grains/legumes) with most meals?",
    "type": "select",
    "options": [
      "Never",
      "Occasionally",
      "Several days per week",
      "Daily"
    ]
  },
  {
    "key": "favorite_foods",
    "label": "Which foods do you regularly enjoy?",
    "type": "multi-select",
    "options": [
      "Red meat",
      "Poultry",
      "Fish/Seafood",
      "Dairy",
      "Eggs",
      "Leafy greens",
      "Beans/Legumes",
      "Whole grains",
      "Nuts/Seeds",
      "Fruits",
      "Vegetables",
      "Sweets",
      "Other"
    ]
  },
  {
    "key": "cravings",
    "label": "What do you often crave?",
    "type": "multi-select",
    "options": [
      "Sweet",
      "Salty",
      "Refined carbs",
      "Fatty",
      "None"
    ]
  },
  {
    "key": "fruit_intake",
    "label": "Which fruits do you eat often?",
    "type": "multi-select",
    "options": [
      "Apples",
      "Bananas",
      "Berries",
      "Citrus fruits",
      "Papaya",
      "Grapefruit",
      "Prunes",
      "Raisins",
      "Watermelon",
      "Avocados",
      "I don't eat fruits regularly"
    ]
  },
  {
    "key": "fruit_frequency",
    "label": "How often do you eat those fruits?",
    "type": "select",
    "showIf": (form: any) => form.fruit_intake && !form.fruit_intake.includes("I don't eat fruits regularly"),
    "options": [
      "Rarely",
      "Sometimes",
      "Weekly",
      "Daily"
    ]
  },
  {
    "key": "vegetable_intake",
    "label": "Which vegetables do you eat often?",
    "type": "multi-select",
    "options": [
      "Spinach",
      "Kale",
      "Broccoli",
      "Carrots",
      "Sweet potatoes",
      "Bell peppers",
      "Mushrooms",
      "Cabbage",
      "Green beans",
      "Lettuce",
      "I don't eat vegetables regularly"
    ]
  },
  {
    "key": "vegetable_frequency",
    "label": "How often do you eat those vegetables?",
    "type": "select",
    "showIf": (form: any) => form.vegetable_intake && !form.vegetable_intake.includes("I don't eat vegetables regularly"),
    "options": [
      "Rarely",
      "Sometimes",
      "Weekly",
      "Daily"
    ]
  },
  {
    "key": "exercise_level",
    "label": "How often do you do physical exercise?",
    "type": "select",
    "options": [
      "Rarely",
      "1–2 times/week",
      "3–5 times/week",
      "Daily"
    ]
  },
  {
    "key": "hydration",
    "label": "How much water do you drink per day?",
    "type": "select",
    "options": [
      "0–2 glasses (0–0.5 L)",
      "3–5 glasses (0.75–1.25 L)",
      "6–8 glasses (1.5–2 L)",
      "9+ glasses (2.25+ L)"
    ]
  },
  {
    "key": "sugar_intake",
    "label": "Roughly how much added sugar do you consume per day?",
    "type": "select",
    "options": [
      "0–25g",
      "26–50g",
      "51–75g",
      "76–100g",
      "100+g"
    ]
  },
  {
    "key": "tea_with_meals",
    "label": "Do you drink tea with meals?",
    "type": "select",
    "options": [
      "Never",
      "Weekly",
      "Daily"
    ]
  },
  {
    "key": "alcohol_use",
    "label": "How often do you consume alcohol?",
    "type": "select",
    "options": [
      "Never",
      "Occasionally",
      "Weekly",
      "Daily",
      "Heavy"
    ]
  },
  {
    "key": "smoking",
    "label": "Do you smoke or use tobacco?",
    "type": "select",
    "options": [
      "Never",
      "Occasionally",
      "Regularly"
    ]
  },
  {
    "key": "sleep_quality",
    "label": "How would you rate your sleep quality?",
    "type": "select",
    "options": [
      "1 - Poor",
      "2",
      "3 - Fair",
      "4",
      "5 - Excellent"
    ]
  },
  {
    "key": "stress_level",
    "label": "How frequently do you feel stressed?",
    "type": "select",
    "options": [
      "Rarely",
      "Sometimes",
      "Often",
      "Always"
    ]
  },
  {
    "key": "time_outside",
    "label": "How much time do you spend outside in daylight most days?",
    "type": "select",
    "options": [
      "<15 min",
      "15–30 min",
      "30–60 min",
      ">60 min"
    ]
  },
  {
    "key": "physical_or_emotional_discomforts",
    "label": "Which of these symptoms do you experience? (Select all that apply)",
    "type": "multi-select",
    "options": [
      "Fatigue",
      "Cold hands and feet",
      "Brittle nails",
      "Hair loss",
      "Poor wound healing",
      "Skin rash/dermatitis",
      "Loss of taste or smell",
      "Bleeding gums",
      "Frequent infections",
      "Slow wound healing",
      "Weakness",
      "Muscle cramps",
      "Irritability",
      "Confusion",
      "Cracks at mouth corners",
      "Goiter",
      "Weight gain",
      "Cold sensitivity",
      "Night vision issues",
      "Dry skin",
      "Vision problems",
      "Easy bruising",
      "Excessive bleeding",
      "Poor bone health",
      "Nerve damage",
      "Memory loss",
      "Headaches",
      "Joint pain"
    ]
  },
  {
    "key": "celiac_or_ibd",
    "label": "Have you been diagnosed with celiac disease or inflammatory bowel disease (IBD)?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "chronic_diarrhea",
    "label": "Do you have chronic diarrhea?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "bariatric_surgery",
    "label": "Have you had bariatric/weight‑loss surgery?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "gi_bleed_history",
    "label": "Any history of GI bleeding (e.g., ulcers, dark stools)?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "medical_history",
    "label": "Any other significant medical history?",
    "type": "multi-select",
    "options": [
      "None",
      "Heart disease",
      "Kidney disease/dialysis",
      "Liver disease",
      "Diabetes",
      "HIV/AIDS",
      "Genetic disorder",
      "Malabsorption",
      "Other"
    ]
  },
  {
    "key": "medication_use",
    "label": "Are you currently on long‑term medications?",
    "type": "multi-select",
    "options": [
      "None",
      "Proton‑pump inhibitor (PPI)",
      "Antibiotics (recent/long term)",
      "Anticoagulants",
      "Diuretics",
      "Other"
    ]
  },
  {
    "key": "ppi_use",
    "label": "Do you regularly use acid‑reducing meds (PPIs)?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "pregnancy_status",
    "label": "Are you currently pregnant?",
    "type": "select",
    "options": [
      "Yes",
      "No",
      "Not applicable"
    ]
  },
  {
    "key": "postpartum_12mo",
    "label": "Have you been postpartum in the last 12 months?",
    "type": "select",
    "options": [
      "Yes",
      "No",
      "Not applicable"
    ]
  },
  {
    "key": "menses_flow",
    "label": "If you menstruate, how heavy is your flow typically?",
    "type": "select",
    "options": [
      "Not applicable",
      "Light",
      "Normal",
      "Heavy"
    ]
  },
  {
    "key": "menses_duration_days",
    "label": "If applicable, how many days does your period usually last?",
    "type": "select",
    "options": [
      "0",
      "1–3",
      "4–6",
      "7+"
    ]
  },
  {
    "key": "lactation",
    "label": "Are you currently lactating/breastfeeding?",
    "type": "select",
    "options": [
      "Yes",
      "No",
      "Not applicable"
    ]
  },
  {
    "key": "blood_donation_12mo",
    "label": "Have you donated blood in the last 12 months?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "immune_health",
    "label": "How would you describe your immune health?",
    "type": "select",
    "options": [
      "Strong",
      "Average",
      "Weakened",
      "Frequently sick"
    ]
  },
  {
    "key": "overweight",
    "label": "Would you consider yourself overweight?",
    "type": "select",
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "blood_pressure",
    "label": "What is your blood pressure?",
    "type": "select",
    "options": [
      "<120/80",
      "120/80–129/84",
      "130/85–139/89",
      "140/90+",
      "Unknown"
    ]
  },
  {
    "key": "ldl",
    "label": "LDL cholesterol range?",
    "type": "select",
    "options": [
      "<100 mg/dL",
      "100–129 mg/dL",
      "130–159 mg/dL",
      "160–189 mg/dL",
      "190+ mg/dL",
      "Unknown"
    ]
  },
  {
    "key": "blood_glucose",
    "label": "Fasting blood glucose status?",
    "type": "select",
    "options": [
      "Normal",
      "Pre‑diabetic",
      "Diabetic",
      "Unsure"
    ]
  },
  {
    "key": "nutrientGuess",
    "label": "Which nutrients do you think you may be deficient in?",
    "type": "multi-select",
    "options": [
      "Iron",
      "Zinc",
      "Vitamin D",
      "B12",
      "Magnesium",
      "Calcium",
      "Folate (B9)",
      "Vitamin C",
      "Other"
    ]
  },
  {
    "key": "supplement_use",
    "label": "Are you currently taking any supplements?",
    "type": "multi-select",
    "options": [
      "None",
      "Multivitamin",
      "Iron",
      "Zinc",
      "Vitamin D",
      "Calcium",
      "Vitamin C",
      "Vitamin B12",
      "Folate (B9)",
      "Magnesium",
      "Fish oil",
      "Biotin",
      "Other"
    ]
  },
  {
    "key": "alcohol_use",
    "label": "How often do you consume alcohol?",
    "type": "select",
    "showIf": (form: any) => !form.age || !form.age.includes('<18'),
    "options": [
      "Never",
      "Occasionally",
      "Weekly",
      "Daily",
      "Heavy"
    ]
  },
  {
    "key": "pregnancy_status",
    "label": "Are you currently pregnant?",
    "type": "select",
    "showIf": (form: any) => form.biological_sex === 'Female',
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "postpartum_12mo",
    "label": "Have you been postpartum in the last 12 months?",
    "type": "select",
    "showIf": (form: any) => form.biological_sex === 'Female',
    "options": [
      "Yes",
      "No"
    ]
  },
  {
    "key": "menses_flow",
    "label": "How heavy is your menstrual flow typically?",
    "type": "select",
    "showIf": (form: any) => form.biological_sex === 'Female' && form.pregnancy_status !== 'Yes',
    "options": [
      "Light",
      "Normal", 
      "Heavy",
      "I don't menstruate"
    ]
  },
  {
    "key": "menses_duration_days",
    "label": "How many days does your period usually last?",
    "type": "select",
    "showIf": (form: any) => form.biological_sex === 'Female' && form.menses_flow && form.menses_flow !== "I don't menstruate",
    "options": [
      "1–3",
      "4–6",
      "7+"
    ]
  },
  {
    "key": "lactation",
    "label": "Are you currently lactating/breastfeeding?",
    "type": "select",
    "showIf": (form: any) => form.biological_sex === 'Female',
    "options": [
      "Yes",
      "No"
    ]
  }
];

export default function Quiz() {
  const [step, setStep] = useState(0);
  const [form, setForm] = useState<Record<string, any>>({});
  const [selectedOptions, setSelectedOptions] = useState<string[]>([]);
  const [showLoader, setShowLoader] = useState(false);
  const [startRedirect, setStartRedirect] = useState(false);
  const [analysisResults, setAnalysisResults] = useState<any>(null);
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [, setLocation] = useLocation();
  const [heightFeet, setHeightFeet] = useState("");
  const [heightInches, setHeightInches] = useState("");

  const submitQuizMutation = useMutation({
    mutationFn: async (data: { responses: Record<string, any> }) => {
      const response = await apiRequest('POST', '/api/analyze', data);
      const result = await response.json();
      return result;
    },
  });

  // Filter questions based on conditional logic
  const getFilteredQuestions = () => {
    return questions.filter(question => {
      if (question.showIf) {
        return question.showIf(form);
      }
      return true;
    });
  };

  const filteredQuestions = getFilteredQuestions();
  const current = filteredQuestions[step];
  const total = filteredQuestions.length;
  const progress = Math.round(((step + 1) / total) * 100);

  // Debug logging
  useEffect(() => {
    if (current) {
      console.log('Current question:', {
        step,
        key: current.key,
        label: current.label,
        optionsPreview: current.options?.slice(0, 2)
      });
    }
  }, [step, current]);

  const handleInput = (value: string | string[]) => {
    const newForm = { ...form, [current.key]: value };
    setForm(newForm);
    
    // Re-filter questions with the new form data
    const newFilteredQuestions = questions.filter(question => {
      if (question.showIf) {
        return question.showIf(newForm);
      }
      return true;
    });
    
    if (step < newFilteredQuestions.length - 1) {
      setStep(step + 1);
    } else {
      setShowLoader(true);
    }
  };

  const handleBack = () => {
    if (step > 0) {
      setStep(step - 1);
    }
  };

  const toggleOption = (option: string) => {
    setSelectedOptions((prev) =>
      prev.includes(option)
        ? prev.filter((item) => item !== option)
        : [...prev, option]
    );
  };

  const submitMultiSelect = () => {
    const newForm = { ...form, [current.key]: selectedOptions };
    setForm(newForm);
    setSelectedOptions([]);
    
    // Re-filter questions with the new form data
    const newFilteredQuestions = questions.filter(question => {
      if (question.showIf) {
        return question.showIf(newForm);
      }
      return true;
    });
    
    if (step < newFilteredQuestions.length - 1) {
      setStep(step + 1);
    } else {
      setShowLoader(true);
    }
  };

  const submitHeight = () => {
    const heightValue = heightFeet && heightInches ? `${heightFeet}ft ${heightInches}in` : heightFeet ? `${heightFeet}ft` : heightInches ? `${heightInches}in` : "Not provided";
    
    const newForm = { ...form, [current.key]: heightValue };
    setForm(newForm);
    setHeightFeet("");
    setHeightInches("");
    
    // Re-filter questions with the new form data
    const newFilteredQuestions = questions.filter(question => {
      if (question.showIf) {
        return question.showIf(newForm);
      }
      return true;
    });
    
    if (step < newFilteredQuestions.length - 1) {
      setStep(step + 1);
    } else {
      setShowLoader(true);
    }
  };

  useEffect(() => {
    if (showLoader && !analysisResults) {
      const sendFormToBackend = async () => {
        try {
          const result = await submitQuizMutation.mutateAsync({ responses: form });
          console.log("Analysis result:", result);
          console.log("Analysis structure:", JSON.stringify(result, null, 2));
          
          // Extract the analysis data correctly
          const analysisData = result?.analysis || result;
          console.log("Extracted analysis data:", analysisData);
          setAnalysisResults(analysisData);
          
          // Results will stay visible until user clicks continue button
        } catch (err) {
          console.error("Error sending data to backend:", err);
          setAnalysisError(err instanceof Error ? err.message : "Analysis failed. Please try again.");
          
          // Show error, then allow user to return home
          setTimeout(() => setStartRedirect(true), 5000);
        }
      };

      sendFormToBackend();
    }
  }, [showLoader, form, setLocation, submitQuizMutation, analysisResults]);

  const renderQuestion = () => {
    if (current.type === "input") {
      return (
        <Input
          type="text"
          placeholder={current.placeholder}
          onKeyDown={(e) =>
            e.key === "Enter" && handleInput((e.target as HTMLInputElement).value)
          }
          className="w-full max-w-sm mx-auto px-4 py-4 rounded-full border focus:outline-none focus:ring-2 focus:ring-primary text-black dark:text-white bg-white dark:bg-gray-900"
          data-testid={`input-${current.key}`}
        />
      );
    }
    
    if (current.type === "select") {
      return (
        <div className="space-y-4 max-w-sm mx-auto" key={`select-${current.key}`}>
          {current.options?.map((opt, index) => (
            <Button
              key={`${current.key}-${opt}-${index}`}
              onClick={() => handleInput(opt)}
              variant="outline"
              className="w-full bg-white dark:bg-gray-800 text-primary dark:text-white border-2 border-primary dark:border-primary rounded-full py-4 px-6 shadow-sm hover:bg-primary hover:text-white dark:hover:bg-primary dark:hover:text-white transition-all duration-200 text-center min-h-[52px] font-medium"
              data-testid={`button-option-${index}`}
            >
              {opt}
            </Button>
          ))}
        </div>
      );
    }
    
    if (current.type === "multi-select") {
      return (
        <div className="space-y-4 max-w-sm mx-auto" key={`multi-${current.key}`}>
          {current.options?.map((opt, index) => (
            <Button
              key={`${current.key}-${opt}-${index}`}
              onClick={() => toggleOption(opt)}
              variant="outline"
              className={`w-full text-center border-2 border-primary dark:border-primary rounded-full py-4 px-6 transition-all duration-200 min-h-[52px] font-medium ${
                selectedOptions.includes(opt)
                  ? "bg-primary text-white shadow-md"
                  : "bg-white dark:bg-gray-800 text-primary dark:text-white hover:bg-primary hover:text-white dark:hover:bg-primary dark:hover:text-white"
              }`}
              data-testid={`button-multi-option-${index}`}
            >
              {opt}
            </Button>
          ))}
          <Button
            onClick={submitMultiSelect}
            disabled={selectedOptions.length === 0}
            className="w-full mt-6 py-4 rounded-full bg-primary text-white font-semibold hover:bg-primary/90 transition-all duration-200 shadow-md hover:shadow-lg disabled:opacity-50"
            data-testid="button-submit-multi-select"
          >
            Continue
          </Button>
        </div>
      );
    }
    
    if (current.component === "heightInput") {
      return (
        <div className="flex flex-col gap-6 max-w-sm mx-auto">
          <div className="flex gap-3 justify-center">
            <div className="flex flex-col items-center space-y-2">
              <Input
                type="number"
                placeholder="5"
                value={heightFeet}
                onChange={(e) => setHeightFeet(e.target.value)}
                className="w-20 px-3 py-4 rounded-lg border text-center text-black dark:text-white bg-white dark:bg-gray-900"
                data-testid="input-height-feet"
              />
              <span className="text-sm text-gray-600 dark:text-gray-400">feet</span>
            </div>
            <div className="flex flex-col items-center space-y-2">
              <Input
                type="number"
                placeholder="6"
                value={heightInches}
                onChange={(e) => setHeightInches(e.target.value)}
                className="w-20 px-3 py-4 rounded-lg border text-center text-black dark:text-white bg-white dark:bg-gray-900"
                data-testid="input-height-inches"
              />
              <span className="text-sm text-gray-600 dark:text-gray-400">inches</span>
            </div>
          </div>
          <Button
            onClick={submitHeight}
            className="w-full py-4 rounded-full bg-primary text-white font-semibold hover:bg-primary/90 transition-all duration-200 shadow-md hover:shadow-lg"
            data-testid="button-submit-height"
          >
            Continue
          </Button>
        </div>
      );
    }
  };

  if (showLoader) {
    return (
      <motion.div
        initial={{ backgroundColor: "#FFFDF8", opacity: 1 }}
        animate={{ backgroundColor: "#FFFDF8", opacity: startRedirect ? 0 : 1 }}
        transition={{ duration: 1 }}
        className="min-h-screen flex flex-col items-center justify-center dark:bg-[#1a1a1a]"
      >
        <Navigation />
        <motion.div
          initial={{ y: 0, opacity: 1 }}
          animate={{ y: startRedirect ? -50 : 0, opacity: startRedirect ? 0 : 1 }}
          transition={{ duration: 1 }}
          className="flex flex-col items-center max-w-md"
        >
          <motion.div
            className="mb-6"
            animate={{ y: [0, -10, 0] }}
            transition={{ repeat: Infinity, duration: 1.2 }}
          >
            <img src={freshpathIcon} alt="FreshPath Logo" width={80} height={80} />
          </motion.div>
          
          {!analysisResults && !analysisError ? (
            <>
              <p className="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-6" data-testid="text-loading">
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
            </>
          ) : (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center space-y-6 w-full"
              data-testid="text-result"
            >
              <h2 className="text-2xl font-bold text-gray-800 dark:text-gray-200 mb-4">
                Your Iron & Zinc Analysis
              </h2>
              
              {analysisResults?.scores ? (
                <div className="space-y-6">
                  {Object.entries(analysisResults.scores)
                    .filter(([nutrient, result]: [string, any]) => 
                      (nutrient === 'Iron' || nutrient === 'Zinc') && 
                      typeof result?.deficiency_probability === 'number'
                    )
                    .map(([nutrient, result]: [string, any]) => {
                    const riskLevel = result.deficiency_probability > 0.7 ? 'high' : 
                                     result.deficiency_probability > 0.4 ? 'moderate' : 'low';
                    
                    const nutrientInfo = {
                      'Iron': {
                        emoji: '🩸',
                        purpose: 'carries oxygen through your body and supports energy levels',
                        lowSymptoms: 'You\'re likely getting enough iron from your diet.',
                        moderateSymptoms: 'You might experience occasional fatigue or feel tired more easily.',
                        highSymptoms: 'You may feel persistently tired, weak, or notice pale skin and brittle nails.'
                      },
                      'Zinc': {
                        emoji: '⚡',
                        purpose: 'strengthens your immune system and helps wounds heal',
                        lowSymptoms: 'Your zinc levels appear adequate.',
                        moderateSymptoms: 'You might get sick more often or notice slower healing.',
                        highSymptoms: 'You may experience frequent infections, hair loss, or skin problems.'
                      },
                      'Vitamin D': {
                        emoji: '☀️',
                        purpose: 'keeps your bones strong and supports your immune system',
                        lowSymptoms: 'You\'re likely getting adequate vitamin D.',
                        moderateSymptoms: 'You might feel more tired in winter or have achy bones.',
                        highSymptoms: 'You may experience muscle weakness, bone pain, or frequent illness.'
                      },
                      'Vitamin B12': {
                        emoji: '🧠',
                        purpose: 'supports your nervous system and helps make red blood cells',
                        lowSymptoms: 'Your B12 levels appear sufficient.',
                        moderateSymptoms: 'You might notice some memory issues or feel occasionally foggy.',
                        highSymptoms: 'You may experience memory problems, numbness, or persistent fatigue.'
                      }
                    };

                    // Fallback for unknown nutrients
                    const info = nutrientInfo[nutrient as keyof typeof nutrientInfo] || {
                      emoji: '🧪',
                      purpose: 'plays an important role in your overall health and wellbeing',
                      lowSymptoms: 'Your levels appear adequate.',
                      moderateSymptoms: 'You might experience some related health effects.',
                      highSymptoms: 'You may benefit from addressing this nutritional need.'
                    };
                    
                    return (
                      <div key={nutrient} className="bg-white dark:bg-gray-800 rounded-xl p-6 shadow-lg border border-gray-100 dark:border-gray-700">
                        <div className="flex items-start space-x-4">
                          <div className="text-3xl">{info.emoji}</div>
                          <div className="flex-1">
                            <div className="flex items-center justify-between mb-3">
                              <h3 className="text-xl font-bold text-gray-800 dark:text-gray-200">
                                {nutrient}
                              </h3>
                              <div className={`px-3 py-1 rounded-full text-sm font-semibold ${
                                riskLevel === 'high' ? 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-300' :
                                riskLevel === 'moderate' ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-300' :
                                'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300'
                              }`}>
                                {riskLevel === 'high' ? 'High Risk' : 
                                 riskLevel === 'moderate' ? 'Watch This' : 'Looking Good'}
                              </div>
                            </div>
                            
                            <p className="text-gray-600 dark:text-gray-300 mb-4">
                              {nutrient} {info.purpose}.
                            </p>
                            
                            <div className="mb-4">
                              <div className="flex items-center justify-between mb-2">
                                <span className="text-sm text-gray-500 dark:text-gray-400">Deficiency Risk</span>
                                <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                                  {(result.deficiency_probability * 100).toFixed(0)}%
                                </span>
                              </div>
                              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                                <div
                                  className={`h-2 rounded-full transition-all duration-1000 ${
                                    riskLevel === 'high' ? 'bg-red-500' :
                                    riskLevel === 'moderate' ? 'bg-yellow-500' : 'bg-green-500'
                                  }`}
                                  style={{ width: `${(result.deficiency_probability * 100)}%` }}
                                />
                              </div>
                            </div>

                            <div className="mb-4">
                              <h4 className="font-semibold text-gray-800 dark:text-gray-200 mb-2">What this means for you:</h4>
                              <p className="text-gray-600 dark:text-gray-300 text-sm">
                                {riskLevel === 'high' ? info.highSymptoms :
                                 riskLevel === 'moderate' ? info.moderateSymptoms :
                                 info.lowSymptoms}
                              </p>
                            </div>

                            {result.risk_factors && result.risk_factors.length > 0 && (
                              <div className="mb-4">
                                <h4 className="font-semibold text-gray-800 dark:text-gray-200 mb-2">Why you might be at risk:</h4>
                                <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
                                  {result.risk_factors.map((factor: string, index: number) => (
                                    <li key={index} className="flex items-center space-x-2">
                                      <span className="w-1.5 h-1.5 bg-orange-500 rounded-full"></span>
                                      <span>{factor}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {result.recommendations && result.recommendations.length > 0 && (
                              <div>
                                <h4 className="font-semibold text-gray-800 dark:text-gray-200 mb-2">What you can do:</h4>
                                <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
                                  {result.recommendations.map((rec: string, index: number) => (
                                    <li key={index} className="flex items-center space-x-2">
                                      <span className="w-1.5 h-1.5 bg-green-500 rounded-full"></span>
                                      <span>{rec}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                    );
                  })}
                  
                  <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-xl p-6 mt-8">
                    <div className="flex items-start space-x-3">
                      <div className="text-2xl">💡</div>
                      <div>
                        <h3 className="font-bold text-blue-800 dark:text-blue-300 mb-2">Important Note</h3>
                        <p className="text-blue-700 dark:text-blue-400 text-sm leading-relaxed">
                          This analysis is for educational purposes and shouldn't replace professional medical advice. 
                          If you're concerned about nutritional deficiencies, consider consulting with a healthcare 
                          provider or registered dietitian for personalized guidance and blood tests.
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-lg p-4">
                  <p className="text-yellow-800 dark:text-yellow-300 text-sm">
                    Analysis data structure: {JSON.stringify(analysisResults, null, 2)}
                  </p>
                </div>
              )}
              
              <Button 
                onClick={() => setLocation("/")}
                className="mt-6 py-3 px-8 rounded-full bg-primary text-white border border-primary font-semibold hover:bg-primary/90 hover:border-primary/90 transition-all duration-300 shadow-md hover:shadow-lg"
                data-testid="button-continue"
              >
                Continue to Home
              </Button>
            </motion.div>
          )}
          
          {analysisError && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-center space-y-4 w-full"
              data-testid="text-error"
            >
              <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
                <h2 className="text-lg font-semibold text-red-800 dark:text-red-300 mb-2">
                  Analysis Failed
                </h2>
                <p className="text-red-700 dark:text-red-400 text-sm">
                  {analysisError}
                </p>
              </div>
              
              <Button 
                onClick={() => setLocation("/")}
                className="mt-4 py-3 px-8 rounded-full bg-primary text-white border border-primary font-semibold hover:bg-primary/90 hover:border-primary/90 transition-all duration-300 shadow-md hover:shadow-lg"
                data-testid="button-return-home"
              >
                Return to Home
              </Button>
            </motion.div>
          )}
        </motion.div>
      </motion.div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-[#FFFDF8] to-[#f8f9fa] dark:from-[#1a1a1a] dark:to-[#111] flex flex-col">
      <Navigation />
      <div className="flex-1 flex flex-col justify-center items-center px-6 py-8">
        <div className="w-full max-w-lg text-center space-y-8">
          <p className="uppercase text-xs tracking-wide text-gray-400" data-testid="text-section">
            Question {step + 1} of {total}
          </p>
          <h1 className="text-2xl md:text-3xl font-bold text-black dark:text-white leading-tight px-4" data-testid="text-question-label">
            {current.label}
          </h1>
          <div key={current.key} className="w-full px-4">
            {renderQuestion()}
          </div>
          {step > 0 && (
            <button 
              onClick={handleBack} 
              className="text-sm text-muted-foreground dark:text-primary hover:underline font-medium mt-4 transition-all duration-200"
              data-testid="button-back"
            >
              ← Back
            </button>
          )}
        </div>
        <div className="w-full max-w-lg px-8 mt-8">
          <Progress 
            value={progress} 
            className="h-2 rounded-full bg-gray-200 dark:bg-gray-800"
            data-testid="progress-bar"
          />
        </div>
      </div>
    </div>
  );
}