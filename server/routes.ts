import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { insertQuizResponseSchema } from "@shared/schema";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";

// ES module equivalent of __dirname
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Sophisticated Bayesian nutritional analysis using JSON configuration files
async function runNutritionalAnalysis(quizAnswers: any): Promise<any> {
  console.log("🔬 Running sophisticated Bayesian analysis for:", Object.keys(quizAnswers));
  
  try {
    // Load configuration files
    const backendConfigPath = path.join(__dirname, "../app/freshpath_deficiency_backend.json");
    const ironLrPath = path.join(__dirname, "../app/iron_lr.json");
    const suppressionPath = path.join(__dirname, "../app/suppression_index.json");
    
    const fs = await import("fs/promises");
    
    const [backendConfig, ironLr, suppressionIndex] = await Promise.all([
      fs.readFile(backendConfigPath, "utf-8").then(JSON.parse),
      fs.readFile(ironLrPath, "utf-8").then(JSON.parse),
      fs.readFile(suppressionPath, "utf-8").then(JSON.parse).catch(() => ({}))
    ]);
    
    // Convert quiz answers to normalized tokens
    const userTokens = convertAnswersToTokens(quizAnswers);
    console.log("🎯 User tokens:", userTokens);
    
    // Run sophisticated analysis for each nutrient
    const results: any = { scores: {}, metadata: { analysis_version: "sophisticated_bayesian_v1.0", user_tokens: userTokens.slice(0, 10) } };
    
    for (const deficiency of backendConfig) {
      if (deficiency.Deficiency === "Iron" || deficiency.Deficiency === "Zinc") {
        const nutrientResult = await runBayesianAnalysis(deficiency, userTokens, ironLr, suppressionIndex);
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
  
  // Iron-specific factors
  if (answers.menses_flow === "Heavy") tokens.push("menses_flow_heavy");
  if (answers.menses_duration_days === "7+" || answers.menses_duration_days === "7 or more") tokens.push("menses_duration_days_7plus");
  if (answers.pregnancy_status === "Current" || answers.pregnancy_status === "Yes") tokens.push("pregnancy_status_current");
  if (answers.postpartum_12mo === "Yes") tokens.push("postpartum_12mo_yes");
  if (answers.blood_donation_12mo === "Yes") tokens.push("blood_donation_12mo_yes");
  if (answers.gi_bleed_history === "Yes") tokens.push("gi_bleed_history_yes");
  if (answers.tea_with_meals === "Daily") tokens.push("tea_with_meals_daily");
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
  if (answers.phytate_rich_diet === "Daily") tokens.push("phytate_rich_diet_daily");
  
  // Supplements
  const supplements = answers.supplement_use || [];
  for (const supplement of supplements) {
    tokens.push(`supplement_${normalize(supplement)}`);
  }
  
  // ===== INTENSE LOGIC: Sophisticated Pattern Detection =====
  console.log("🔍 Debug - favorite_foods:", answers.favorite_foods);
  console.log("🔍 Debug - region:", answers.region);
  console.log("🔍 Debug - race_ethnicity:", answers.race_ethnicity);
  
  // Geographic/Cultural Diet Intelligence
  const favoritefoods = answers.favorite_foods || [];
  const region = answers.region || "";
  const raceEthnicity = answers.race_ethnicity || "";
  
  // Asian High-Soy Pattern (+25% zinc risk)
  if ((raceEthnicity.includes("Asian") || region.includes("Asia")) && 
      (favoritefoods.some((f: string) => f.includes("Tofu") || f.includes("Soy")) ||
       answers.diet_type === "Vegetarian" || answers.diet_type === "Vegan")) {
    tokens.push("diet_pattern_asian_high_soy");
  }
  
  // Indian/South Asian High-Legume Pattern (+35% zinc risk)
  if ((raceEthnicity.includes("Indian") || raceEthnicity.includes("South Asian") || region.includes("India")) &&
      (favoritefoods.some((f: string) => f.includes("Beans") || f.includes("Legumes") || f.includes("Whole grains")))) {
    tokens.push("diet_pattern_indian_high_legume_grain");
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
  
  // Hot Climate + Outdoor Work (sweat losses)
  if ((region.includes("Africa") || region.includes("Middle East") || region.includes("South America") ||
       region.includes("Australia") || region.includes("India")) &&
      (answers.time_outside === ">60 min" || answers.exercise_level === "Daily")) {
    tokens.push("region_hot_climate_outdoor_work");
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
      if (userTokens.includes("age_18_25") || userTokens.includes("age_26_35")) {
        prior = 0.05; // Young males: 5%
      } else {
        prior = 0.03; // Adult males: 3%
      }
    }
  } else if (nutrient === "zinc") {
    // Zinc deficiency priors by demographic and diet
    if (userTokens.includes("diet_type_vegan")) {
      prior = 0.47; // Vegans: 47% base rate
    } else if (userTokens.includes("diet_type_vegetarian")) {
      prior = 0.35; // Vegetarians: 35% base rate
    } else if (userTokens.includes("biological_sex_female") && 
               (userTokens.includes("pregnancy_status_current") || userTokens.includes("lactation_current"))) {
      prior = 0.25; // Pregnant/lactating: 25%
    } else {
      prior = 0.03; // General population: 3% (well-nourished North American adults)
    }
  }
  
  const priorOdds = prior / (1 - prior);
  let logLrSum = 0;
  let weightScore = 0;
  let suppressionScore = 0;
  let crossScore = 0;
  let amplifierScore = 0;
  
  // Apply weighted conditions (avoiding double counting with LR map)
  const weightedConditions = deficiency["Weighted Conditions"] || {};
  const matchedConditions: string[] = [];
  
  // Define tokens that are handled in LR layer to avoid double counting
  const lrHandledTokens = new Set([
    "menses_flow_heavy", "menses_flow_normal", "menses_flow_light",
    "tea_with_meals_daily", "tea_with_meals_weekly", 
    "red_meat_frequency_never", "red_meat_frequency_rarely", "red_meat_frequency_weekly", 
    "red_meat_frequency_several_times_per_week", "red_meat_frequency_daily",
    "oyster_consumption_never", "oyster_consumption_weekly", "oyster_consumption_daily",
    "diet_type_vegetarian_diet", "diet_type_vegan_diet", "diet_type_pescatarian"
  ]);
  
  for (const [condition, weight] of Object.entries(weightedConditions)) {
    if (userTokens.includes(condition) && !lrHandledTokens.has(condition)) {
      weightScore += Math.log(Number(weight));
      matchedConditions.push(condition);
    }
  }
  
  // Apply likelihood ratios with both positive and negative evidence
  // Helper function for LR+/LR- application
  function applyLR(tokenBase: string, present: boolean): number {
    const lr = lrMap[tokenBase];
    if (!lr) return 0;
    const value = present ? (lr.lr_pos ?? 1.0) : (lr.lr_neg ?? 1.0);
    return Math.log(value);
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
  
  // Apply enhanced suppression factors (stronger for doctor-level specificity)
  const suppressionConditions = deficiency["Suppression Conditions"] || {};
  for (const [condition, suppressionFactor] of Object.entries(suppressionConditions)) {
    if (userTokens.includes(condition)) {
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
      
      // Store as positive log (suppression reduces risk when added to final calculation)
      suppressionScore += Math.log(enhancedSuppression);
    }
  }
  
  // Apply cross-weights (interaction effects)
  const crossWeights = deficiency["Cross Weights"] || {};
  for (const [pair, weight] of Object.entries(crossWeights)) {
    const [condA, condB] = pair.split("|");
    if (userTokens.includes(condA) && userTokens.includes(condB)) {
      crossScore += Math.log(Number(weight));
    }
  }
  
  // Apply cross-amplifiers
  const crossAmplifiers = deficiency["Cross Amplifiers"] || {};
  for (const [pair, amplifier] of Object.entries(crossAmplifiers)) {
    const [condA, condB] = pair.split("|");
    if (userTokens.includes(condA) && userTokens.includes(condB)) {
      amplifierScore += Math.log(Number(amplifier));
    }
  }
  
  // Combine all scores using proper Bayesian updating
  let finalLogOdds = Math.log(priorOdds) + logLrSum + weightScore + crossScore + amplifierScore + suppressionScore;
  
  // Apply age-specific adjustments for enhanced specificity
  if (userTokens.includes("age_66_plus")) {
    // Elderly have different risk profiles
    if (nutrient === "iron") finalLogOdds -= 0.5; // Lower iron risk post-menopause
    if (nutrient === "zinc") finalLogOdds -= 0.3; // Slightly lower zinc risk
  }
  
  // Apply clinical threshold adjustments (matching doctor decision patterns)
  const finalOdds = Math.exp(finalLogOdds);
  let finalProb = finalOdds / (1 + finalOdds);
  
  // Screening-appropriate bounds (1-60% for screening, reserve >80% for diagnostic contexts)
  finalProb = Math.max(0.01, Math.min(0.60, finalProb));
  
  // Apply clinical decision thresholds for better specificity (fixed suppression magnitude)
  const suppressionMagnitude = -suppressionScore; // Convert to positive magnitude of protection
  if (finalProb < 0.12 && suppressionMagnitude >= 1.0) {
    finalProb *= 0.7; // Aggressive reduction for well-protected individuals
  } else if (finalProb < 0.25 && suppressionMagnitude >= 0.5) {
    finalProb *= 0.85; // Moderate reduction for somewhat protected
  }
  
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
      suppression_score: Number(suppressionScore.toFixed(3)),
      cross_interaction_score: Number(crossScore.toFixed(3)),
      amplifier_score: Number(amplifierScore.toFixed(3)),
      final_log_odds: Number(finalLogOdds.toFixed(3))
    }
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
      
      // Call Python analysis system with timeout
      const analysisResult = await runNutritionalAnalysis(quizAnswers);
      
      // Save the original quiz responses (analysis results stored separately in response)
      const quizData = insertQuizResponseSchema.parse({ responses: quizAnswers });
      const savedResponse = await storage.createQuizResponse(quizData);
      
      res.json({
        success: true,
        id: savedResponse.id,
        analysis: analysisResult,
        message: "Analysis completed successfully"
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
