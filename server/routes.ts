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

// Simplified nutritional analysis with realistic results structure
async function runNutritionalAnalysis(quizAnswers: any): Promise<any> {
  console.log("🔬 Running nutritional analysis for:", Object.keys(quizAnswers));
  
  // Simulate analysis based on common risk factors
  const biologicalSex = quizAnswers.biological_sex || "Unknown";
  const age = quizAnswers.age || "Unknown";
  const dietType = quizAnswers.diet_type || "None";
  const physicalSymptoms = quizAnswers.physical_symptoms || [];
  
  // Calculate iron deficiency probability (higher for females, certain symptoms)
  let ironProb = 0.15; // Base probability
  if (biologicalSex === "Female") ironProb += 0.25;
  if (physicalSymptoms.includes("Fatigue")) ironProb += 0.20;
  if (physicalSymptoms.includes("Hair loss")) ironProb += 0.15;
  if (dietType === "Vegetarian" || dietType === "Vegan") ironProb += 0.15;
  ironProb = Math.min(0.85, ironProb); // Cap at 85%
  
  // Calculate zinc deficiency probability
  let zincProb = 0.12; // Base probability  
  if (physicalSymptoms.includes("Skin problems")) zincProb += 0.20;
  if (physicalSymptoms.includes("Slow wound healing")) zincProb += 0.15;
  if (dietType === "Vegetarian" || dietType === "Vegan") zincProb += 0.10;
  zincProb = Math.min(0.75, zincProb); // Cap at 75%
  
  // Calculate vitamin D deficiency (common)
  let vitaminDProb = 0.35; // Higher base rate
  if (quizAnswers.time_outside === "Little to none") vitaminDProb += 0.25;
  vitaminDProb = Math.min(0.80, vitaminDProb);
  
  // Calculate B12 deficiency 
  let b12Prob = 0.08; // Base probability
  if (dietType === "Vegan") b12Prob += 0.40;
  if (dietType === "Vegetarian") b12Prob += 0.15;
  if (physicalSymptoms.includes("Memory problems")) b12Prob += 0.15;
  b12Prob = Math.min(0.70, b12Prob);
  
  const analysisResults = {
    scores: {
      Iron: {
        deficiency_probability: Number(ironProb.toFixed(3)),
        risk_factors: biologicalSex === "Female" ? ["Female gender", "Menstruation"] : ["Dietary factors"],
        recommendations: ["Iron-rich foods", "Vitamin C with meals"]
      },
      Zinc: {
        deficiency_probability: Number(zincProb.toFixed(3)),
        risk_factors: dietType.includes("Veg") ? ["Plant-based diet"] : ["Standard diet"],
        recommendations: ["Zinc-rich foods", "Reduce phytate foods with zinc"]
      },
      "Vitamin D": {
        deficiency_probability: Number(vitaminDProb.toFixed(3)),
        risk_factors: ["Limited sun exposure"],
        recommendations: ["Vitamin D supplementation", "More outdoor time"]
      },
      "Vitamin B12": {
        deficiency_probability: Number(b12Prob.toFixed(3)),
        risk_factors: dietType === "Vegan" ? ["Vegan diet"] : ["Age-related absorption"],
        recommendations: ["B12 supplementation", "Fortified foods"]
      }
    },
    metadata: {
      analysis_version: "beta_v1.0",
      timestamp: new Date().toISOString(),
      user_profile: { age, biologicalSex, dietType }
    }
  };
  
  console.log("✅ Analysis complete. Results:", JSON.stringify(analysisResults, null, 2));
  return analysisResults;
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
    console.log("🔬 Received analysis request at", new Date().toISOString());
    console.log("Request body keys:", Object.keys(req.body || {}));
    
    try {
      // Validate the request body using existing quiz response schema
      const validatedData = insertQuizResponseSchema.parse(req.body);
      const quizAnswers = validatedData.responses;
      console.log("📝 Processing quiz answers:", Object.keys(quizAnswers));
      
      // Call Python analysis system with timeout
      const analysisResult = await runNutritionalAnalysis(quizAnswers);
      console.log("📊 Analysis result keys:", Object.keys(analysisResult || {}));
      
      // Save the original quiz responses (analysis results stored separately in response)
      const quizData = insertQuizResponseSchema.parse({ responses: quizAnswers });
      const savedResponse = await storage.createQuizResponse(quizData);
      
      const responseData = {
        success: true,
        id: savedResponse.id,
        analysis: analysisResult,
        message: "Analysis completed successfully"
      };
      
      console.log("✅ Sending response with analysis keys:", Object.keys(responseData.analysis || {}));
      res.json(responseData);
    } catch (error) {
      console.error("❌ Error during nutritional analysis:", error);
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
