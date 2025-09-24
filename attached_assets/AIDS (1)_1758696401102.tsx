

"use client"

import React, { useState, useEffect } from "react"
import { AnimatePresence, motion } from "framer-motion"
import { useRouter } from "next/navigation"
import { Progress } from "@/components/ui/progress"
import Image from "next/image"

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
      "18\u201324",
      "25\u201334",
      "35\u201344",
      "45\u201354",
      "55\u201364",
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
      "100\u2013124 lbs",
      "125\u2013149 lbs",
      "150\u2013174 lbs",
      "175\u2013199 lbs",
      "200\u2013224 lbs",
      "225\u2013249 lbs",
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
    "label": "How often do you eat high\u2011phytate foods (whole grains/legumes) with most meals?",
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
      "Avocados"
    ]
  },
  {
    "key": "fruit_frequency",
    "label": "How often do you eat those fruits?",
    "type": "select",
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
      "Lettuce"
    ]
  },
  {
    "key": "vegetable_frequency",
    "label": "How often do you eat those vegetables?",
    "type": "select",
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
      "1\u20132 times/week",
      "3\u20135 times/week",
      "Daily"
    ]
  },
  {
    "key": "hydration",
    "label": "How much water do you drink per day?",
    "type": "select",
    "options": [
      "0\u20132 glasses (0\u20130.5 L)",
      "3\u20135 glasses (0.75\u20131.25 L)",
      "6\u20138 glasses (1.5\u20132 L)",
      "9+ glasses (2.25+ L)"
    ]
  },
  {
    "key": "sugar_intake",
    "label": "Roughly how much added sugar do you consume per day?",
    "type": "select",
    "options": [
      "0\u201325g",
      "26\u201350g",
      "51\u201375g",
      "76\u2013100g",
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
      "15\u201330 min",
      "30\u201360 min",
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
    "label": "Have you had bariatric/weight\u2011loss surgery?",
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
    "label": "Are you currently on long\u2011term medications?",
    "type": "multi-select",
    "options": [
      "None",
      "Proton\u2011pump inhibitor (PPI)",
      "Antibiotics (recent/long term)",
      "Anticoagulants",
      "Diuretics",
      "Other"
    ]
  },
  {
    "key": "ppi_use",
    "label": "Do you regularly use acid\u2011reducing meds (PPIs)?",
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
      "1\u20133",
      "4\u20136",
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
      "120/80\u2013129/84",
      "130/85\u2013139/89",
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
      "100\u2013129 mg/dL",
      "130\u2013159 mg/dL",
      "160\u2013189 mg/dL",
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
      "Pre\u2011diabetic",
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
  }
];





export default function AIDS() {
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({})
  const [selectedSupplements, setSelectedSupplements] = useState<string[]>([])
  const [showLoader, setShowLoader] = useState(false)
  const [startRedirect, setStartRedirect] = useState(false)
  const router = useRouter()

  const current = questions[step]
  const total = questions.length
  const progress = Math.round(((step + 1) / total) * 100)

  const handleInput = (value: string | string[]) => {
    
    setForm({ ...form, [current.key]: value })
    if (step < total - 1) setStep(step + 1)
    else setShowLoader(true)
  }

  const handleBack = () => step > 0 && setStep(step - 1)

  const toggleSupplement = (option: string) => {
    setSelectedSupplements((prev) =>
      prev.includes(option)
        ? prev.filter((item) => item !== option)
        : [...prev, option]
    )
  }

  const submitSupplements = () => {
  // 1) record the multi-select answer
  setForm(prev => ({ ...prev, [current.key]: selectedSupplements }))

  // 2) if there are more questions, advance step and reset
  if (step < total - 1) {
    setStep(step + 1)
    setSelectedSupplements([])
  } else {
    // only now start the loader/redirect
    setShowLoader(true)
  }
}


  useEffect(() => {
    if (showLoader) {
      const sendFormToBackend = async () => {
        try {
          const response = await fetch("http://localhost:8000/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ answers: form }),
          })
          const data = await response.json()
          localStorage.setItem("freshpath_results", JSON.stringify(data.deficiency_risk))
        } catch (err) {
          console.error("Error sending data to backend:", err)
        }
      }
  
      sendFormToBackend()
      
      const timeout = setTimeout(() => setStartRedirect(true), 2500)
      const redirect = setTimeout(() => router.push("/results"), 5000)
  
      return () => {
        clearTimeout(timeout)
        clearTimeout(redirect)
      }
    }
  }, [showLoader, form, router])
  

  const renderQuestion = () => {
    if (current.type === "input") {
      return (
        <input
          type="text"
          placeholder={current.placeholder}
          onKeyDown={(e) =>
            e.key === "Enter" && handleInput((e.target as HTMLInputElement).value)
          }
          className="w-full px-4 py-3 rounded-full border focus:outline-none focus:ring-2 focus:ring-orange-500 text-black dark:text-white bg-white dark:bg-gray-900"
        />
      )
    }
    if (current.type === "select") {
      return (
        <div className="space-y-3">
          {current.options.map((opt) => (
            <button
              key={opt}
              onClick={() => handleInput(opt)}
              className="w-full bg-white dark:bg-gray-900 text-black dark:text-white border border-orange-500 rounded-full py-3 px-6 shadow-sm hover:bg-orange-50 dark:hover:bg-gray-800 transition"
            >
              {opt}
            </button>
          ))}
        </div>
      )
    }
    if (current.type === "multi-select") {
      return (
        <div className="space-y-3">
          {current.options.map((opt) => (
            <button
              key={opt}
              onClick={() => toggleSupplement(opt)}
              className={`w-full text-left border border-orange-500 rounded-full py-3 px-6 transition ${
                selectedSupplements.includes(opt)
                  ? "bg-orange-500 text-white"
                  : "bg-white dark:bg-gray-900 text-black dark:text-white"
              }`}
            >
              {opt}
            </button>
          ))}
          <button
            onClick={submitSupplements}
            className="w-full mt-4 py-3 rounded-full bg-gradient-to-r from-orange-400 to-orange-600 text-white font-semibold"
          >
            Finish
          </button>
        </div>
      )
    }
    if (current.component === "heightInput") {
      return (
        <div className="flex flex-col gap-2">
          <div className="flex gap-2 mb-2">
            <input
              type="number"
              placeholder="ft"
              className="w-1/2 px-4 py-3 rounded-lg border text-center text-black dark:text-white bg-white dark:bg-gray-900"
            />
            <input
              type="number"
              placeholder="in"
              className="w-1/2 px-4 py-3 rounded-lg border text-center text-black dark:text-white bg-white dark:bg-gray-900"
            />
          </div>
          <button
            onClick={() => handleInput("5ft 10in")}
            className="w-full py-3 rounded-full bg-gradient-to-r from-orange-400 to-orange-600 text-white font-semibold"
          >
            Continue
          </button>
        </div>
      )
    }
  }

  if (showLoader) {
    return (
      <motion.div
        initial={{ backgroundColor: "#FFFDF8", opacity: 1 }}
        animate={{ backgroundColor: "#FFFDF8", opacity: startRedirect ? 0 : 1 }}
        transition={{ duration: 1 }}
        className="min-h-screen flex flex-col items-center justify-center dark:bg-[#1a1a1a]"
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
            <Image src="/freshpath-icon.png" alt="FreshPath Logo" width={80} height={80} />
          </motion.div>
          <p className="text-xl font-semibold text-gray-700 dark:text-gray-300 mb-6">Mapping your healthiest route...</p>
          <div className="relative w-8 h-8">
            {[...Array(8)].map((_, i) => (
              <motion.div
                key={i}
                className="absolute w-1.5 h-1.5 bg-orange-600 rounded-full"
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
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-[#FFFDF8] to-[#f8f9fa] dark:from-[#1a1a1a] dark:to-[#111] flex flex-col justify-between items-center px-6 pt-10 pb-6">
      <div className="w-full max-w-md text-center space-y-6">
        <p className="uppercase text-xs tracking-wide text-gray-400">Basics</p>
        <h1 className="text-2xl font-bold text-black dark:text-white">{current.label}</h1>
        <AnimatePresence mode="wait">
          <motion.div
            key={current.key}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
            className="w-full"
          >
            {renderQuestion()}
          </motion.div>
        </AnimatePresence>
        {step > 0 && (
          <button onClick={handleBack} className="text-sm text-gray-400 hover:underline">
            ← Back
          </button>
        )}
      </div>
      <div className="w-full max-w-md">
        <Progress value={progress} className="h-2 rounded-full bg-gray-200 dark:bg-gray-800" />
      </div>
    </div>
  )
}