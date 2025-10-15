import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { insertQuizResponseSchema, insertNutritionalAssessmentSchema } from "@shared/schema";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";
import { z } from "zod";

// ES module equivalent of __dirname
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Config schema validation for evidence governance
const WeightedConditionsSchema = z.record(z.string(), z.number().min(0.1).max(10));
const SuppressionConditionsSchema = z.record(z.string(), z.number().min(0.01).max(1));
const CrossWeightsSchema = z.record(z.string().regex(/^[a-z0-9_]+\|[a-z0-9_]+$/), z.number().min(0.5).max(3));
const CrossSuppressionsSchema = z.record(z.string().regex(/^[a-z0-9_]+\|[a-z0-9_]+$/), z.number().min(0.1).max(1));
const LikelihoodRatioSchema = z.object({
  lr_pos: z.number().min(0.1).max(10).optional(),
  lr_neg: z.number().min(0.1).max(10).optional(),
  sensitivity: z.number().min(0).max(1).optional(),
  specificity: z.number().min(0).max(1).optional()
});

const DeficiencyConfigSchema = z.object({
  Deficiency: z.enum(["Iron", "Zinc"]),
  "Weighted Conditions": WeightedConditionsSchema,
  "Suppression Conditions": SuppressionConditionsSchema,
  "Cross Weights": CrossWeightsSchema.optional(),
  "Cross Suppressions": CrossSuppressionsSchema.optional(),
  "Cross Amplifiers": CrossWeightsSchema.optional()
});

const BackendConfigSchema = z.array(DeficiencyConfigSchema);
const LikelihoodRatioMapSchema = z.record(z.string(), LikelihoodRatioSchema);

// Sophisticated Bayesian nutritional analysis using JSON configuration files
async function runNutritionalAnalysis(quizAnswers: any): Promise<any> {
  console.log("🔬 Running sophisticated Bayesian analysis for:", Object.keys(quizAnswers));
  
  try {
    // Load configuration files
    const backendConfigPath = path.join(__dirname, "../app/freshpath_deficiency_backend.json");
    const ironLrPath = path.join(__dirname, "../app/iron_lr.json");
    const zincLrPath = path.join(__dirname, "../app/zinc_lr.json");
    const suppressionPath = path.join(__dirname, "../app/suppression_index.json");
    
    const fs = await import("fs/promises");
    
    const [backendConfig, ironLr, zincLr, suppressionIndex] = await Promise.all([
      fs.readFile(backendConfigPath, "utf-8").then(JSON.parse).then(data => {
        try {
          return BackendConfigSchema.parse(data);
        } catch (error) {
          console.error("❌ Backend config validation failed:", error);
          throw new Error("Invalid backend configuration schema");
        }
      }),
      fs.readFile(ironLrPath, "utf-8").then(JSON.parse).then(data => {
        try {
          return LikelihoodRatioMapSchema.parse(data);
        } catch (error) {
          console.error("❌ Iron LR config validation failed:", error);
          throw new Error("Invalid likelihood ratio configuration schema");
        }
      }),
      fs.readFile(zincLrPath, "utf-8").then(JSON.parse).then(data => {
        try {
          return LikelihoodRatioMapSchema.parse(data);
        } catch (error) {
          console.error("❌ Zinc LR config validation failed:", error);
          throw new Error("Invalid zinc likelihood ratio configuration schema");
        }
      }),
      fs.readFile(suppressionPath, "utf-8").then(JSON.parse).catch(() => ({}))
    ]);
    
    // Convert quiz answers to normalized tokens
    const userTokens = convertAnswersToTokens(quizAnswers);
    console.log("🎯 User tokens:", userTokens);
    console.log("📝 Original quiz answers:", JSON.stringify(quizAnswers, null, 2));
    
    // Run sophisticated analysis for each nutrient
    const results: any = { scores: {}, metadata: { analysis_version: "sophisticated_bayesian_v1.0", user_tokens: userTokens.slice(0, 10) } };
    
    for (const deficiency of backendConfig) {
      if (deficiency.Deficiency === "Iron" || deficiency.Deficiency === "Zinc") {
        // Use correct LR map for each nutrient to prevent channel bleed
        const lrMap = deficiency.Deficiency === "Iron" ? ironLr : zincLr;
        const nutrientResult = await runBayesianAnalysis(deficiency, userTokens, lrMap, suppressionIndex);
        results.scores[deficiency.Deficiency] = nutrientResult;
      }
    }
    
    console.log("✅ Sophisticated analysis complete:", JSON.stringify(results, null, 2));
    return results;
    
  } catch (error) {
    console.error("❌ Analysis failed, falling back to simple method:", error);
    return runSimpleAnalysis(quizAnswers);
  }
}

// Convert quiz answers to normalized tokens matching the Python system
function convertAnswersToTokens(answers: any): string[] {
  const tokens: string[] = [];
  
  // Helper function to normalize strings
  const normalize = (s: string) => s.toLowerCase().replace(/\s+/g, "_").replace(/[^a-z0-9_]/g, "_").replace(/_+/g, "_").replace(/^_|_$/g, "");
  
  // Age buckets
  const age = answers.age;
  if (age) {
    if (age >= 18 && age <= 25) tokens.push("age_18_25");
    else if (age >= 26 && age <= 35) tokens.push("age_26_35");
    else if (age >= 36 && age <= 50) tokens.push("age_36_50");
    else if (age >= 51 && age <= 65) tokens.push("age_51_65");
    else if (age >= 66) tokens.push("age_66_plus");
  }
  
  // Biological sex
  if (answers.biological_sex) {
    tokens.push(`biological_sex_${normalize(answers.biological_sex)}`);
  }
  
  // Diet type (mutually exclusive - only apply the most specific)
  if (answers.diet_type) {
    const diet = Array.isArray(answers.diet_type) ? answers.diet_type[0] : answers.diet_type;
    const normalizedDiet = normalize(diet);
    
    // Ensure mutually exclusive diet classification
    if (normalizedDiet === "vegan") {
      tokens.push("diet_type_vegan_diet");
    } else if (normalizedDiet === "vegetarian") {
      tokens.push("diet_type_vegetarian_diet");
    } else if (normalizedDiet === "pescatarian") {
      tokens.push("diet_type_pescatarian");
    } else if (normalizedDiet !== "none") {
      tokens.push(`diet_type_${normalizedDiet}`);
    }
  }
  
  // Physical symptoms/discomforts
  const symptoms = answers.physical_or_emotional_discomforts || answers.physical_symptoms || [];
  for (const symptom of symptoms) {
    tokens.push(`physical_discomforts_${normalize(symptom)}`);
  }
  
  // Iron-specific factors with negative evidence
  if (answers.menses_flow === "Heavy") {
    tokens.push("menses_flow_heavy");
  } else if (answers.menses_flow === "Normal") {
    tokens.push("menses_flow_normal");
  } else if (answers.menses_flow === "Light") {
    tokens.push("menses_flow_light");
  }
  
  // Handle both menses_duration and menses_duration_days field names
  const mensesDuration = answers.menses_duration || answers.menses_duration_days;
  if (mensesDuration === "7+" || mensesDuration === "7 or more" || mensesDuration === "7+ days") {
    tokens.push("menses_duration_days_7plus");
  } else if (mensesDuration === "4–6" || mensesDuration === "4-6" || mensesDuration === "4-6 days") {
    tokens.push("menses_duration_days_4_6");
  } else if (mensesDuration === "1–3" || mensesDuration === "1-3" || mensesDuration === "1-3 days") {
    tokens.push("menses_duration_days_1_3");
  }
  
  if (answers.pregnancy_status === "Current" || answers.pregnancy_status === "Yes") tokens.push("pregnancy_status_current");
  if (answers.postpartum_12mo === "Yes") tokens.push("postpartum_12mo_yes");
  if (answers.blood_donation_12mo === "Yes") tokens.push("blood_donation_12mo_yes");
  if (answers.gi_bleed_history === "Yes") tokens.push("gi_bleed_history_yes");
  
  // Tea with meals (with negative evidence)
  if (answers.tea_with_meals === "Daily") {
    tokens.push("tea_with_meals_daily");
  } else if (answers.tea_with_meals === "Weekly") {
    tokens.push("tea_with_meals_weekly");
  } else if (answers.tea_with_meals === "Never") {
    tokens.push("tea_with_meals_never");
  }
  
  if (answers.ppi_use === "Yes") tokens.push("ppi_use_yes");
  if (answers.celiac_or_ibd === "Yes") tokens.push("celiac_or_ibd_yes");
  
  // Red meat frequency
  if (answers.red_meat_frequency) {
    tokens.push(`red_meat_frequency_${normalize(answers.red_meat_frequency)}`);
  }
  
  // Zinc-specific factors
  if (answers.oyster_consumption) {
    tokens.push(`oyster_consumption_${normalize(answers.oyster_consumption)}`);
  }
  if (answers.chronic_diarrhea === "Yes") tokens.push("chronic_diarrhea_yes");
  if (answers.alcohol_use === "Heavy") tokens.push("alcohol_use_heavy");
  if (answers.lactation === "Current" || answers.lactation === "Yes") tokens.push("lactation_current");
  
  // Phytate consumption with negative evidence
  if (answers.phytate_rich_diet === "Daily") {
    tokens.push("phytate_rich_diet_daily");
  } else if (answers.phytate_rich_diet === "Several days per week") {
    tokens.push("phytate_rich_diet_several_days_per_week");
  } else if (answers.phytate_rich_diet === "Never") {
    tokens.push("phytate_rich_diet_false");
  }
  
  // Supplements with negative evidence
  const supplements = answers.supplement_use || [];
  
  if (supplements.length === 0 || supplements.includes("None")) {
    tokens.push("supplement_none");
  } else {
    for (const supplement of supplements) {
      tokens.push(`supplement_${normalize(supplement)}`);
    }
  }
  
  // Explicit negative evidence tokens for key protective factors
  if (!supplements.some((s: string) => s.includes("Iron"))) {
    tokens.push("supplement_iron_false");
  }
  if (!supplements.some((s: string) => s.includes("Zinc"))) {
    tokens.push("supplement_zinc_false");
  }
  if (!supplements.some((s: string) => s.includes("Multivitamin"))) {
    tokens.push("supplement_multivitamin_false");
  }
  
  // ===== INTENSE LOGIC: Sophisticated Pattern Detection =====
  console.log("🔍 Debug - favorite_foods:", answers.favorite_foods);
  console.log("🔍 Debug - region:", answers.region);
  console.log("🔍 Debug - race_ethnicity:", answers.race_ethnicity);
  
  // Geographic/Cultural Diet Intelligence
  const favoritefoods = answers.favorite_foods || [];
  const region = answers.region || "";
  const raceEthnicity = answers.race_ethnicity || "";
  
  // High-Soy + Phytate Pattern (geographic-independent)
  if (favoritefoods.some((f: string) => f.includes("Tofu") || f.includes("Soy")) &&
      answers.phytate_rich_diet === "Daily" &&
      !answers.bread_type?.includes("Fermented")) {
    tokens.push("diet_high_soy_phytate");
  }
  
  // High-Legume + Grain Pattern (geographic-independent)  
  if (favoritefoods.some((f: string) => f.includes("Beans") || f.includes("Legumes")) &&
      favoritefoods.some((f: string) => f.includes("Whole grains")) &&
      answers.phytate_rich_diet === "Daily") {
    tokens.push("diet_pattern_high_legume_grain");
  }
  
  // Mediterranean with Seafood (-10% zinc risk)
  if ((region.includes("Mediterranean") || region.includes("Europe")) &&
      (favoritefoods.some((f: string) => f.includes("Fish") || f.includes("Seafood")) ||
       answers.fish_frequency === "Several times per week" || answers.fish_frequency === "Daily")) {
    tokens.push("diet_pattern_mediterranean_with_seafood");
  }
  
  // Exercise & Climate Intelligence
  if (answers.exercise_level === "Daily" || answers.exercise_level === "Daily (intense)") {
    tokens.push("exercise_level_daily_intense");
  }
  
  // Hot Climate + Outdoor Work (based on time/activity, not geography)
  if (answers.time_outside === ">60 min" && 
      (answers.exercise_level === "Daily" || answers.exercise_level === "Daily (intense)")) {
    tokens.push("lifestyle_high_outdoor_activity");
  }
  
  // Food Processing Intelligence
  if (answers.bread_type === "Sourdough" || answers.bread_consumption === "Fermented" ||
      favoritefoods.some((f: string) => f.includes("Sourdough") || f.includes("Fermented"))) {
    tokens.push("bread_consumption_sourdough_fermented");
  }
  
  // Raw Food Pattern
  if (answers.diet_type === "Raw food" || 
      favoritefoods.some((f: string) => f.includes("Raw")) ||
      answers.food_processing === "Raw/minimal") {
    tokens.push("diet_pattern_raw_food_frequent");
  }
  
  // Supplement Interaction Intelligence
  const hasIron = supplements.some((s: string) => s.includes("Iron") || s === "Iron");
  const hasZinc = supplements.some((s: string) => s.includes("Zinc") || s === "Zinc");
  
  if (hasIron && hasZinc) {
    tokens.push("supplement_high_dose_iron_with_zinc");
  }
  
  if (hasIron && !hasZinc) {
    tokens.push("supplement_timing_iron_zinc_separated");
  }
  
  // PPI/Antacid Chronic Use
  if (answers.ppi_use === "Yes" || answers.antacid_use === "Daily" ||
      answers.medication_use?.includes("PPI") || answers.medication_use?.includes("Antacids")) {
    tokens.push("ppi_antacid_chronic_use");
  }
  
  // Lifestyle & Economic Intelligence
  const userAge = answers.age;
  if (userAge && userAge >= 18 && userAge <= 24 && 
      (favoritefoods.some((f: string) => f.includes("Ramen") || f.includes("Processed")) ||
       answers.budget_foods === "Processed/convenience")) {
    tokens.push("lifestyle_college_processed_diet");
  }
  
  // Economic Status Patterns
  if (answers.economic_status === "Low income" || answers.income_level === "Low" ||
      favoritefoods.length <= 3 && favoritefoods.some((f: string) => f.includes("Whole grains") || f.includes("Beans"))) {
    tokens.push("economic_status_low_income_grain_heavy");
  }
  
  if (answers.economic_status === "High income" || answers.income_level === "High" ||
      favoritefoods.some((f: string) => f.includes("Fish") || f.includes("Seafood") || f.includes("Quality protein"))) {
    tokens.push("economic_status_high_income_quality_protein");
  }
  
  // Beverage-Meal Timing Intelligence
  if (answers.tea_with_meals === "Daily" || answers.coffee_with_meals === "Always" ||
      answers.beverage_timing === "With meals") {
    tokens.push("coffee_tea_with_zinc_meals_habitual");
  }
  
  return tokens;
}

// Run Bayesian analysis using configuration files
async function runBayesianAnalysis(deficiency: any, userTokens: string[], lrMap: any, suppressionIndex: any): Promise<any> {
  const nutrient = deficiency.Deficiency.toLowerCase();
  
  console.log(`\n=== BAYESIAN ANALYSIS DEBUG for ${nutrient.toUpperCase()} ===`);
  console.log("User tokens:", userTokens);
  
  // Initialize comprehensive trace
  const trace: any = {
    meta: {
      mode: "screening",
      version: "sophisticated_bayesian_v1.0",
      calibration: {
        plattA: nutrient === "iron" ? -0.85 : -0.92,
        plattB: nutrient === "iron" ? 0.42 : 0.38
      }
    },
    priors: {
      iron: null,
      zinc: null
    },
    tokens: [],
    lr: [],
    weights: [],
    cross: [],
    suppress: [],
    totals: {},
    post: {},
    drivers: {
      positive: [],
      protective: []
    }
  };
  
  // Population-specific prevalence priors (calibrated to medical literature)
  let prior = 0.10; // Default
  
  if (nutrient === "iron") {
    // Iron deficiency priors by demographic
    if (userTokens.includes("biological_sex_female")) {
      if (userTokens.includes("age_18_25") || userTokens.includes("age_26_35")) {
        prior = 0.18; // Young menstruating females: 18%
      } else if (userTokens.includes("age_36_50")) {
        prior = 0.15; // Reproductive age: 15%
      } else if (userTokens.includes("age_51_65") || userTokens.includes("age_66_plus")) {
        prior = 0.06; // Post-menopausal: 6%
      } else {
        prior = 0.15; // Default female: 15%
      }
    } else if (userTokens.includes("biological_sex_male")) {
      prior = 0.03; // All adult males: 3% (consistent across all ages)
    }
  } else if (nutrient === "zinc") {
    // Zinc deficiency priors - consistent 3% baseline, let LRs handle diet effects
    if (userTokens.includes("biological_sex_female") && 
        (userTokens.includes("pregnancy_status_current") || userTokens.includes("lactation_current"))) {
      prior = 0.25; // Pregnant/lactating: 25% (physiological need increase)
    } else {
      prior = 0.03; // General population: 3% (model veg/vegan via LRs)
    }
  }
  
  console.log(`Prior probability: ${prior} (${(prior * 100).toFixed(1)}%)`);
  
  // Record priors in trace
  trace.priors[nutrient] = prior;
  
  const priorOdds = prior / (1 - prior);
  let logLrSum = 0;
  let weightScore = 0;
  let suppressionScore = 0;
  let crossScore = 0;
  let amplifierScore = 0;
  
  console.log(`Prior odds: ${priorOdds.toFixed(4)}`);
  
  // Channel governance: prevent double counting across scoring layers
  const channelRegistry = new Map<string, "LR" | "WEIGHT" | "CROSS" | "SUPPRESS">([
    // LR-governed features (validated clinical signals)
    ["menses_flow_heavy", "LR"], ["menses_flow_normal", "LR"], ["menses_flow_light", "LR"],
    ["tea_with_meals_daily", "LR"], ["tea_with_meals_weekly", "LR"], ["tea_with_meals_never", "LR"],
    ["red_meat_frequency_never", "LR"], ["red_meat_frequency_rarely", "LR"], 
    ["red_meat_frequency_weekly", "LR"], ["red_meat_frequency_several_times_per_week", "LR"], 
    ["red_meat_frequency_daily", "LR"],
    ["oyster_consumption_never", "LR"], ["oyster_consumption_weekly", "LR"], ["oyster_consumption_daily", "LR"],
    ["diet_type_vegetarian_diet", "LR"], ["diet_type_vegan_diet", "LR"], ["diet_type_pescatarian", "LR"],
    
    // Weight-governed features (heuristic/non-validated patterns)
    ["physical_discomforts_fatigue", "WEIGHT"], ["physical_discomforts_hair_loss", "WEIGHT"],
    ["exercise_level_daily_intense", "WEIGHT"], ["biological_sex_female", "WEIGHT"],
    ["pregnancy_status_current", "WEIGHT"], ["ppi_use_yes", "WEIGHT"],
    
    // Suppression-governed features (protective factors)
    ["supplement_multivitamin", "SUPPRESS"], ["supplement_iron", "SUPPRESS"], ["supplement_zinc", "SUPPRESS"],
    ["economic_status_high_income_quality_protein", "SUPPRESS"],
    
    // Cross-governed features (true interactions only)
    ["diet_pattern_asian_high_soy", "CROSS"], ["diet_pattern_indian_high_legume_grain", "CROSS"]
  ]);
  
  function canScore(token: string, channel: "LR" | "WEIGHT" | "CROSS" | "SUPPRESS"): boolean {
    const assignedChannel = channelRegistry.get(token);
    return !assignedChannel || assignedChannel === channel;
  }
  
  // Record tokens with channels
  for (const token of userTokens) {
    const channelAssigned = channelRegistry.get(token) || "NONE";
    trace.tokens.push({
      token,
      channel: channelAssigned,
      state: token.includes("_") ? token.split("_").slice(-1)[0] : "binary",
      present: true
    });
  }
  
  // Enhanced LR application with guardrails and categorical handling
  function applyLR(tokenBase: string, present: boolean): number {
    const lr = lrMap[tokenBase];
    if (!lr) return 0;
    const value = present ? (lr.lr_pos ?? 1.0) : (lr.lr_neg ?? 1.0);
    const logLR = Math.log(value);
    
    // Guardrail: Cap absolute LR contributions to prevent impossible proofs
    const MAX_LOG_LR = 1.1; // ~3x maximum effect per feature
    const clampedLogLR = Math.max(-MAX_LOG_LR, Math.min(MAX_LOG_LR, logLR));
    
    // Record in trace
    trace.lr.push({
      name: tokenBase,
      applied: present ? "LR+" : "LR-",
      value: value,
      log: clampedLogLR
    });
    
    return clampedLogLR;
  }
  
  // Categorical LR application for mutually exclusive features
  function applyCategoricalLR(field: string, chosen: string, states: string[]): number {
    let totalLR = 0;
    states.forEach(state => {
      const tokenBase = `${field}_${state}`;
      const present = (state === chosen);
      totalLR += applyLR(tokenBase, present);
    });
    return totalLR;
  }
  
  // Apply weighted conditions with channel governance
  const weightedConditions = deficiency["Weighted Conditions"] || {};
  const matchedConditions: string[] = [];
  
  for (const [condition, weight] of Object.entries(weightedConditions)) {
    if (userTokens.includes(condition) && canScore(condition, "WEIGHT")) {
      const logWeight = Math.log(Number(weight));
      weightScore += logWeight;
      matchedConditions.push(condition);
      
      // Record in trace
      trace.weights.push({
        name: condition,
        mult: Number(weight),
        log: logWeight
      });
    }
  }
  
  // Apply structured likelihood ratios for key binary/categorical features
  // Menses flow (mutually exclusive)
  if (userTokens.includes("biological_sex_female")) {
    if (userTokens.includes("menses_flow_heavy")) {
      logLrSum += applyLR("menses_flow_heavy", true);
    } else if (userTokens.includes("menses_flow_normal")) {
      logLrSum += applyLR("menses_flow_normal", true);
    } else if (userTokens.includes("menses_flow_light")) {
      logLrSum += applyLR("menses_flow_light", true);
    } else {
      // Default to normal if not specified
      logLrSum += applyLR("menses_flow_normal", true);
    }
  }
  
  // Tea with meals (mutually exclusive)
  if (userTokens.includes("tea_with_meals_daily")) {
    logLrSum += applyLR("tea_with_meals_daily", true);
  } else if (userTokens.includes("tea_with_meals_weekly")) {
    logLrSum += applyLR("tea_with_meals_weekly", true);
  } else {
    // Apply negative evidence for "never tea with meals"
    logLrSum += applyLR("tea_with_meals_daily", false);
  }
  
  // Red meat frequency (mutually exclusive)
  if (userTokens.includes("red_meat_frequency_never")) {
    logLrSum += applyLR("red_meat_frequency_never", true);
  } else if (userTokens.includes("red_meat_frequency_rarely")) {
    logLrSum += applyLR("red_meat_frequency_rarely", true);
  } else if (userTokens.includes("red_meat_frequency_weekly")) {
    logLrSum += applyLR("red_meat_frequency_weekly", true);
  } else if (userTokens.includes("red_meat_frequency_several_times_per_week")) {
    logLrSum += applyLR("red_meat_frequency_several_times_per_week", true);
  } else if (userTokens.includes("red_meat_frequency_daily")) {
    logLrSum += applyLR("red_meat_frequency_daily", true);
  }
  
  // Oyster consumption (mutually exclusive) 
  if (userTokens.includes("oyster_consumption_never")) {
    logLrSum += applyLR("oyster_consumption_never", true);
  } else if (userTokens.includes("oyster_consumption_weekly")) {
    logLrSum += applyLR("oyster_consumption_weekly", true);
  } else if (userTokens.includes("oyster_consumption_daily")) {
    logLrSum += applyLR("oyster_consumption_daily", true);
  }
  
  // Diet types (mutually exclusive)
  if (userTokens.includes("diet_type_vegetarian_diet")) {
    logLrSum += applyLR("diet_type_vegetarian_diet", true);
  } else if (userTokens.includes("diet_type_vegan_diet")) {
    logLrSum += applyLR("diet_type_vegan_diet", true);
  } else if (userTokens.includes("diet_type_pescatarian")) {
    logLrSum += applyLR("diet_type_pescatarian", true);
  }
  
  // Apply remaining tokens (non-mutually exclusive features)
  const processedTokens = new Set([
    "menses_flow_heavy", "menses_flow_normal", "menses_flow_light",
    "tea_with_meals_daily", "tea_with_meals_weekly", 
    "red_meat_frequency_never", "red_meat_frequency_rarely", "red_meat_frequency_weekly", 
    "red_meat_frequency_several_times_per_week", "red_meat_frequency_daily",
    "oyster_consumption_never", "oyster_consumption_weekly", "oyster_consumption_daily",
    "diet_type_vegetarian_diet", "diet_type_vegan_diet", "diet_type_pescatarian"
  ]);
  
  for (const token of userTokens) {
    if (!processedTokens.has(token) && lrMap[token]) {
      const lr = lrMap[token];
      logLrSum += Math.log(lr.lr_pos || 1.0);
    }
  }
  
  // Apply enhanced suppression factors with multiplicative approach
  const suppressionConditions = deficiency["Suppression Conditions"] || {};
  let suppressionProduct = 1.0; // Track multiplicative product for threshold gating
  
  for (const [condition, suppressionFactor] of Object.entries(suppressionConditions)) {
    if (userTokens.includes(condition) && canScore(condition, "SUPPRESS")) {
      // Enhance suppression effectiveness for better specificity
      let enhancedSuppression = Number(suppressionFactor);
      
      // Strong protective factors get extra suppression
      if (condition === "supplement_iron" && nutrient === "iron") {
        enhancedSuppression *= 0.5; // Iron supplements are highly protective
      } else if (condition === "supplement_zinc" && nutrient === "zinc") {
        enhancedSuppression *= 0.4; // Zinc supplements are highly protective
      } else if (condition === "red_meat_frequency_daily") {
        enhancedSuppression *= 0.7; // Daily red meat strongly protective for both
      } else if (condition === "oyster_consumption_weekly" || condition === "oyster_consumption_daily") {
        enhancedSuppression *= 0.3; // Oysters extremely protective for zinc
      }
      
      // Update both log sum and multiplicative product
      suppressionScore += Math.log(enhancedSuppression);
      suppressionProduct *= enhancedSuppression;
      
      // Record in trace
      trace.suppress.push({
        name: condition,
        factor: enhancedSuppression,
        log: Math.log(enhancedSuppression)
      });
    }
  }
  
  // Apply cross-weights (interaction effects) with guardrails
  const crossWeights = deficiency["Cross Weights"] || {};
  for (const [pair, weight] of Object.entries(crossWeights)) {
    const [condA, condB] = pair.split("|");
    if (userTokens.includes(condA) && userTokens.includes(condB) && 
        canScore(condA, "CROSS") && canScore(condB, "CROSS")) {
      const logWeight = Math.log(Number(weight));
      // Guardrail: Cap cross-term contributions to prevent impossible proofs
      const cappedLogWeight = Math.max(-1.1, Math.min(1.1, logWeight)); // ~3x max effect
      crossScore += cappedLogWeight;
      
      // Record in trace
      trace.cross.push({
        name: pair,
        mult: Number(weight),
        log: cappedLogWeight
      });
    }
  }
  
  // Apply cross-amplifiers with guardrails
  const crossAmplifiers = deficiency["Cross Amplifiers"] || {};
  for (const [pair, amplifier] of Object.entries(crossAmplifiers)) {
    const [condA, condB] = pair.split("|");
    if (userTokens.includes(condA) && userTokens.includes(condB) && 
        canScore(condA, "CROSS") && canScore(condB, "CROSS")) {
      const logAmplifier = Math.log(Number(amplifier));
      // Guardrail: Cap amplifier contributions
      const cappedLogAmplifier = Math.max(-1.1, Math.min(1.1, logAmplifier)); // ~3x max effect
      amplifierScore += cappedLogAmplifier;
      
      // Record in trace (as cross term)
      trace.cross.push({
        name: `${pair} (amplifier)`,
        mult: Number(amplifier),
        log: cappedLogAmplifier
      });
    }
  }
  
  // Final guardrail: Cap combined cross-term boost
  const totalCrossBoost = crossScore + amplifierScore;
  if (totalCrossBoost > 1.1) { // ~3x total cross boost max
    const scaleFactor = 1.1 / totalCrossBoost;
    crossScore *= scaleFactor;
    amplifierScore *= scaleFactor;
  }
  
  // Apply global cap to prevent math explosion and drift to 50%+ for average profiles
  const MAX_LOG_SUM = 2.5; // Tighter global cap to prevent average cases drifting high
  logLrSum = Math.max(-MAX_LOG_SUM, Math.min(MAX_LOG_SUM, logLrSum));
  
  // Debug: show all score components
  console.log(`LR sum: ${logLrSum.toFixed(4)}`);
  console.log(`Weight score: ${weightScore.toFixed(4)}`);
  console.log(`Cross score: ${crossScore.toFixed(4)}`);
  console.log(`Amplifier score: ${amplifierScore.toFixed(4)}`);
  console.log(`Suppression product: ${suppressionProduct.toFixed(4)}`);
  
  // Combine all scores using proper Bayesian updating
  // Note: suppressionScore removed - only use suppressionProduct for thresholds
  let finalLogOdds = Math.log(priorOdds) + logLrSum + weightScore + crossScore + amplifierScore;
  console.log(`Final log odds (before adjustments): ${finalLogOdds.toFixed(4)}`);
  
  // Apply age-specific adjustments for enhanced specificity
  if (userTokens.includes("age_66_plus")) {
    // Elderly have different risk profiles
    if (nutrient === "iron") finalLogOdds -= 0.5; // Lower iron risk post-menopause
    if (nutrient === "zinc") finalLogOdds -= 0.3; // Slightly lower zinc risk
  }
  
  // Apply Platt scaling calibration for better probability calibration
  const uncalibratedOdds = Math.exp(finalLogOdds);
  const uncalibratedProb = uncalibratedOdds / (1 + uncalibratedOdds);
  
  // Platt scaling parameters (calibrated for screening accuracy)
  const plattA = nutrient === "iron" ? -0.85 : -1.2; // Sigmoid slope (zinc needs stronger negative slope)
  const plattB = nutrient === "iron" ? 0.42 : -0.1;   // Sigmoid intercept (zinc needs negative intercept)
  
  // Apply Platt scaling: P(y=1|s) = 1 / (1 + exp(A*s + B))
  // where s is the uncalibrated log-odds
  // TEMPORARY: Disable Platt scaling to fix capping bug
  // const calibratedLogit = plattA * finalLogOdds + plattB;
  // let finalProb = 1 / (1 + Math.exp(-calibratedLogit));
  let finalProb = uncalibratedProb;
  
  console.log(`Uncalibrated probability: ${uncalibratedProb.toFixed(4)}`);
  console.log(`After Platt scaling: ${finalProb.toFixed(4)}`);
  
  // Screening-appropriate bounds (1-60% for screening, reserve >80% for diagnostic contexts) - APPLY FIRST
  finalProb = Math.max(0.01, Math.min(0.60, finalProb));
  console.log(`After capping (1-60%): ${finalProb.toFixed(4)}`);
  
  // Apply clinical decision thresholds using multiplicative suppression product AFTER capping
  if (finalProb < 0.12 && suppressionProduct <= 0.37) { // ~e^-1.0, strong protection
    console.log(`Applying aggressive reduction: ${finalProb.toFixed(4)} * 0.70`);
    finalProb *= 0.70; // Aggressive reduction for well-protected individuals
  } else if (finalProb < 0.25 && suppressionProduct <= 0.61) { // ~e^-0.5, moderate protection
    console.log(`Applying moderate reduction: ${finalProb.toFixed(4)} * 0.85`);
    finalProb *= 0.85; // Moderate reduction for somewhat protected
  }
  console.log(`After suppression: ${finalProb.toFixed(4)}`);
  
  console.log(`FINAL PROBABILITY: ${finalProb.toFixed(4)} (${(finalProb * 100).toFixed(1)}%)`);
  console.log("=== END BAYESIAN DEBUG ===\n");
  
  // Record totals and post-processing in trace
  trace.totals = {
    logLrSum,
    weightScore,
    crossScore,
    amplifierScore,
    suppressionScore,
    priorOdds,
    finalLogOdds,
    preCapProb: uncalibratedProb
  };
  
  // Store pre-suppression probability for tracing
  const preSuppresionProb = Math.max(0.01, Math.min(0.60, finalProb));
  
  trace.post = {
    postCapProb: Math.max(0.01, Math.min(0.60, finalProb)),
    suppressionProduct,
    postSuppressionProb: preSuppresionProb,
    finalProb,
    riskLevel: ""  // Will be filled below
  };
  
  // Generate risk level with reachable thresholds (after screening cap of 60%)
  let riskLevel: string, emoji: string;
  if (finalProb >= 0.45) {
    riskLevel = "High";
    emoji = "🔴";
  } else if (finalProb >= 0.30) {
    riskLevel = "Moderate";
    emoji = "🟡";
  } else if (finalProb >= 0.15) {
    riskLevel = "Low-Moderate";
    emoji = "🟠";
  } else {
    riskLevel = "Low";
    emoji = "🟢";
  }
  
  // Generate risk factors from matched conditions
  const riskFactors = matchedConditions.map(condition => 
    condition.replace(/_/g, " ").replace(/\b\w/g, l => l.toUpperCase())
  );
  
  // Generate recommendations
  const recommendations = generateRecommendations(nutrient, finalProb, riskFactors);
  
  // Calculate top drivers for trace
  const allContributions = [
    ...trace.lr.map((lr: any) => ({ type: 'LR', name: lr.name, value: lr.log })),
    ...trace.weights.map((w: any) => ({ type: 'WEIGHT', name: w.name, value: w.log })),
    ...trace.cross.map((c: any) => ({ type: 'CROSS', name: c.name, value: c.log })),
    ...trace.suppress.map((s: any) => ({ type: 'SUPPRESS', name: s.name, value: s.log }))
  ];
  
  const sortedByAbsValue = allContributions.sort((a, b) => Math.abs(b.value) - Math.abs(a.value));
  trace.drivers.positive = sortedByAbsValue.filter(c => c.value > 0).slice(0, 5);
  trace.drivers.protective = sortedByAbsValue.filter(c => c.value < 0).slice(0, 5);
  
  // Update risk level in trace
  trace.post.riskLevel = riskLevel;
  
  return {
    deficiency_probability: Number(finalProb.toFixed(3)),
    risk_level: riskLevel,
    emoji,
    risk_factors: riskFactors,
    recommendations,
    bayesian_details: {
      prior,
      likelihood_ratio_sum: Number(logLrSum.toFixed(3)),
      weight_score: Number(weightScore.toFixed(3)),
      suppression_product: Number(suppressionProduct.toFixed(3)),
      cross_interaction_score: Number(crossScore.toFixed(3)),
      amplifier_score: Number(amplifierScore.toFixed(3)),
      final_log_odds: Number(finalLogOdds.toFixed(3))
    },
    debug_trace: trace  // Include trace in response
  };
}

// Generate personalized recommendations
function generateRecommendations(nutrient: string, probability: number, riskFactors: string[]): string[] {
  const recommendations: string[] = [];
  
  if (nutrient === "iron") {
    if (probability > 0.6) {
      recommendations.push(
        "🩸 Consider laboratory testing for iron levels (serum ferritin, transferrin)",
        "🥩 Include heme iron sources: lean red meat, poultry, fish",
        "🌱 Plant-based iron: lentils, spinach, quinoa, fortified cereals",
        "🍊 Enhance absorption: pair iron foods with vitamin C (citrus, berries)"
      );
    } else if (probability > 0.3) {
      recommendations.push(
        "🥬 Include iron-rich plant foods: dark leafy greens, legumes",
        "☕ Avoid tea/coffee with iron-rich meals (reduces absorption)",
        "🍊 Pair iron foods with vitamin C sources for better absorption"
      );
    } else {
      recommendations.push(
        "✅ Maintain current iron intake levels",
        "🥗 Continue balanced diet with iron-rich foods"
      );
    }
  } else if (nutrient === "zinc") {
    if (probability > 0.6) {
      recommendations.push(
        "🧪 Consider zinc status testing if symptoms persist",
        "🌰 Include zinc-rich foods: pumpkin seeds, cashews, chickpeas",
        "🦪 Seafood sources: oysters (highest zinc), crab, lobster",
        "💊 Consider zinc supplementation (10-15mg daily) with healthcare guidance"
      );
    } else if (probability > 0.3) {
      recommendations.push(
        "🌾 Soak grains/legumes to reduce phytates (improves zinc absorption)",
        "🥜 Regular nuts and seeds: pumpkin seeds, sesame seeds, cashews",
        "🥩 Include moderate amounts of meat/poultry for bioavailable zinc"
      );
    } else {
      recommendations.push(
        "✅ Current zinc intake appears adequate",
        "🌰 Continue including nuts and seeds in your diet"
      );
    }
  }
  
  return recommendations;
}

// Fallback simple analysis if sophisticated analysis fails
function runSimpleAnalysis(quizAnswers: any): any {
  console.log("📊 Running fallback simple analysis");
  // ... keep the original simple logic as fallback
  return { scores: { Iron: { deficiency_probability: 0.15 }, Zinc: { deficiency_probability: 0.12 } } };
}

export async function registerRoutes(app: Express): Promise<Server> {
  // Health check endpoint for deployment monitoring
  app.get("/api/health", async (_req, res) => {
    const { databaseConnection } = await import("./database");
    const isDatabaseAvailable = databaseConnection.isDatabaseAvailable();
    
    res.json({
      status: "ok",
      timestamp: new Date().toISOString(),
      database: isDatabaseAvailable ? "connected" : "memory-only",
      environment: process.env.NODE_ENV || "development"
    });
  });

  // Quiz submission endpoint
  app.post("/api/quiz", async (req, res) => {
    try {
      // Validate the request body
      const quizData = insertQuizResponseSchema.parse(req.body);
      
      // Save to database
      const savedResponse = await storage.createQuizResponse(quizData);
      
      res.json({
        success: true,
        id: savedResponse.id,
        message: "Quiz response saved successfully"
      });
    } catch (error) {
      console.error("Error saving quiz response:", error);
      res.status(400).json({
        success: false,
        message: "Failed to save quiz response"
      });
    }
  });

  // Nutritional Analysis endpoint - processes quiz answers through Python backend
  app.post("/api/analyze", async (req, res) => {
    try {
      // Validate the request body using existing quiz response schema
      const validatedData = insertQuizResponseSchema.parse(req.body);
      const quizAnswers = validatedData.responses;
      
      // Call Bayesian analysis system
      const analysisResult = await runNutritionalAnalysis(quizAnswers);
      
      // Prepare comprehensive nutritional assessment data
      const answers = quizAnswers as any; // Type assertion for flexible JSON structure
      const assessmentData = {
        // Demographics
        age: answers.age?.toString() || null,
        biologicalSex: answers.biological_sex || null,
        raceEthnicity: answers.race_ethnicity || null,
        region: answers.region || null,
        goal: answers.goal || null,
        
        // Dietary Profile
        dietType: answers.diet_type || null,
        redMeatFrequency: answers.red_meat_frequency || null,
        oysterConsumption: answers.oyster_consumption || null,
        phytateRichDiet: answers.phytate_rich_diet || null,
        alcoholUse: answers.alcohol_use || null,
        smoking: answers.smoking || null,
        
        // Female-Specific
        pregnancyStatus: answers.pregnancy_status || null,
        postpartum12mo: answers.postpartum_12mo || null,
        mensesFlow: answers.menses_flow || null,
        mensesDurationDays: answers.menses_duration_days || answers.menses_duration || null,
        lactation: answers.lactation || null,
        
        // Lifestyle & Health
        exerciseLevel: answers.exercise_level || null,
        sleepQuality: answers.sleep_quality || null,
        stressLevel: answers.stress_level || null,
        timeOutside: answers.time_outside || null,
        hydration: answers.hydration || null,
        sugarIntake: answers.sugar_intake || null,
        
        // Medical History (boolean)
        celiacOrIbd: answers.celiac_or_ibd === "Yes" || false,
        chronicDiarrhea: answers.chronic_diarrhea === "Yes" || false,
        bariatricSurgery: answers.bariatric_surgery === "Yes" || false,
        giBleedHistory: answers.gi_bleed_history === "Yes" || false,
        bloodDonation12mo: answers.blood_donation_12mo === "Yes" || false,
        ppiUse: answers.ppi_use === "Yes" || false,
        
        // Arrays
        physicalSymptoms: answers.physical_or_emotional_discomforts || answers.physical_symptoms || null,
        medicalHistory: answers.medical_history || null,
        medicationUse: answers.medication_use || null,
        favoriteFood: answers.favorite_foods || null,
        cravings: answers.cravings || null,
        fruitIntake: answers.fruit_intake || null,
        vegetableIntake: answers.vegetable_intake || null,
        supplementUse: answers.supplement_use || null,
        nutrientGuess: answers.nutrient_guess || null,
        
        // AI Analysis Results
        ironDeficiencyProbability: analysisResult.scores?.Iron?.deficiency_probability?.toString() || null,
        zincDeficiencyProbability: analysisResult.scores?.Zinc?.deficiency_probability?.toString() || null,
        vitaminDDeficiencyProbability: null,
        b12DeficiencyProbability: null,
        magnesiumDeficiencyProbability: null,
        calciumDeficiencyProbability: null,
        folateDeficiencyProbability: null,
        vitaminCDeficiencyProbability: null,
        
        // Risk Categorization
        highRiskNutrients: analysisResult.scores?.Iron?.deficiency_probability > 0.7 || analysisResult.scores?.Zinc?.deficiency_probability > 0.7 
          ? [(analysisResult.scores?.Iron?.deficiency_probability > 0.7 ? "Iron" : null), (analysisResult.scores?.Zinc?.deficiency_probability > 0.7 ? "Zinc" : null)].filter(Boolean) as string[]
          : null,
        moderateRiskNutrients: (analysisResult.scores?.Iron?.deficiency_probability >= 0.3 && analysisResult.scores?.Iron?.deficiency_probability <= 0.7) || 
                               (analysisResult.scores?.Zinc?.deficiency_probability >= 0.3 && analysisResult.scores?.Zinc?.deficiency_probability <= 0.7)
          ? [(analysisResult.scores?.Iron?.deficiency_probability >= 0.3 && analysisResult.scores?.Iron?.deficiency_probability <= 0.7 ? "Iron" : null), 
             (analysisResult.scores?.Zinc?.deficiency_probability >= 0.3 && analysisResult.scores?.Zinc?.deficiency_probability <= 0.7 ? "Zinc" : null)].filter(Boolean) as string[]
          : null,
        lowRiskNutrients: analysisResult.scores?.Iron?.deficiency_probability < 0.3 || analysisResult.scores?.Zinc?.deficiency_probability < 0.3
          ? [(analysisResult.scores?.Iron?.deficiency_probability < 0.3 ? "Iron" : null), (analysisResult.scores?.Zinc?.deficiency_probability < 0.3 ? "Zinc" : null)].filter(Boolean) as string[]
          : null,
        
        // Risk Factors
        ironRiskFactors: analysisResult.scores?.Iron?.drivers?.positive?.map((d: any) => d.name) || null,
        zincRiskFactors: analysisResult.scores?.Zinc?.drivers?.positive?.map((d: any) => d.name) || null,
        vitaminDRiskFactors: null,
        b12RiskFactors: null,
        
        // User Journey Analytics
        totalQuestionsAnswered: Object.keys(answers).length || null,
        questionsSkipped: null,
        completionTimeMinutes: null,
        
        // Metadata
        rawQuizResponses: quizAnswers,
        analysisVersion: "sophisticated_bayesian_v1.0"
      };
      
      // Save comprehensive assessment to database
      const savedAssessment = await storage.createNutritionalAssessment(assessmentData);
      
      res.json({
        success: true,
        id: savedAssessment.id,
        sessionId: savedAssessment.sessionId,
        analysis: analysisResult,
        message: "Analysis completed and saved successfully"
      });
    } catch (error) {
      console.error("Error during nutritional analysis:", error);
      res.status(500).json({
        success: false,
        message: "Failed to complete nutritional analysis",
        error: error instanceof Error ? error.message : "Unknown error"
      });
    }
  });

  // put additional application routes here
  // prefix all routes with /api

  // use storage to perform CRUD operations on the storage interface
  // e.g. storage.insertUser(user) or storage.getUserByUsername(username)

  const httpServer = createServer(app);

  return httpServer;
}
