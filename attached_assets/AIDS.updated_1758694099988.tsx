

"use client"

import React, { useState, useEffect } from "react"
import { AnimatePresence, motion } from "framer-motion"
import { useRouter } from "next/navigation"
import { Progress } from "@/components/ui/progress"
import Image from "next/image"


const questions = [
  // Core demographics
  { key: "biological_sex", label: "What is your biological sex?", type: "select", options: ["Female", "Male"] },

  // Diet + intake exposures
  { key: "diet_type", label: "Do you follow a specific diet?", type: "select", options: ["Omnivore","Vegetarian","Vegan","Pescatarian","Other"] },
  { key: "red_meat_frequency", label: "How often do you eat red meat (beef, lamb)?", type: "select", options: ["Never","Rarely","Weekly","Most days"] },
  { key: "oyster_consumption", label: "How often do you eat oysters?", type: "select", options: ["Never","Rarely","Monthly","Weekly"] },
  { key: "phytate_rich_diet", label: "Do you frequently eat high‑phytate foods (bran cereals, large amounts of legumes, unleavened whole grains)?", type: "select", options: ["Never","Occasionally","Daily"] },

  // GI + absorption
  { key: "celiac_or_ibd", label: "Have you ever been told you have celiac disease or inflammatory bowel disease (Crohn’s/ulcerative colitis)?", type: "select", options: ["No","Yes"] },
  { key: "chronic_diarrhea", label: "Do you have chronic diarrhea (lasting >4 weeks) or frequent loose stools?", type: "select", options: ["No","Yes"] },
  { key: "bariatric_surgery", label: "Have you had bariatric/weight‑loss surgery?", type: "select", options: ["No","Yes"] },
  { key: "ppi_use", label: "Do you use acid‑reducing medicines (PPI like omeprazole) most days?", type: "select", options: ["No","Yes"] },

  // Inhibitors / beverage patterns
  { key: "tea_with_meals", label: "How often do you drink tea or coffee WITH meals?", type: "select", options: ["Never","Weekly","Daily"] },

  // Blood losses / special states
  { key: "blood_donation_12mo", label: "Have you donated blood in the past 12 months?", type: "select", options: ["No","Yes"] },
  { key: "gi_bleed_history", label: "Have you ever had a GI bleed (e.g., black stools, ulcers, diagnosed bleeding)?", type: "select", options: ["No","Yes"] },

  // Female‑specific
  { key: "pregnancy_status", label: "Are you currently pregnant?", type: "select", options: ["No","Yes"], showIf: (form) => form["biological_sex"] === "Female" },
  { key: "postpartum_12mo", label: "Have you been pregnant in the last 12 months (postpartum)?", type: "select", options: ["No","Yes"], showIf: (form) => form["biological_sex"] === "Female" },
  { key: "lactation", label: "Are you currently breastfeeding (lactating)?", type: "select", options: ["No","Yes"], showIf: (form) => form["biological_sex"] === "Female" },
  { key: "menses_flow", label: "Typical period flow?", type: "select", options: ["None","Light","Normal","Heavy"], showIf: (form) => form["biological_sex"] === "Female" },
  { key: "menses_duration_days", label: "How many days does your period usually last?", type: "input", placeholder: "Enter a number (0–10)", showIf: (form) => form["biological_sex"] === "Female" },

  // Alcohol
  { key: "alcohol_use", label: "How much alcohol do you usually drink?", type: "select", options: ["None","Rarely","Moderate","Heavy"] },

  // Symptom clusters used by the model
  { key: "physical_or_emotional_discomforts", label: "Do you have any of these symptoms?", type: "multi-select", options: [
    "Fatigue","Brittle nails","Cold hands and feet","Hair loss","Poor wound healing","Skin rash / dermatitis","Loss of taste or smell","Frequent infections"
  ]},
]





export default function AIDS() {
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({})
  const [selectedSupplements, setSelectedSupplements] = useState<string[]>([])
  const [showLoader, setShowLoader] = useState(false)
  const [startRedirect, setStartRedirect] = useState(false)
  const router = useRouter()

  const visibleQuestions = questions.filter(q => !q.showIf || q.showIf(form))
  const current = visibleQuestions[step]
  const total = visibleQuestions.length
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
            body: JSON.stringify({ answers: form ,
            panel: ["iron","zinc"]}) // let the API know we only want these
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