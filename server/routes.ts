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

// Function to run nutritional analysis using Python backend
async function runNutritionalAnalysis(quizAnswers: any): Promise<any> {
  return new Promise((resolve, reject) => {
    try {
      // Path to the Python analysis script
      const pythonScriptPath = path.join(__dirname, "../app/aids_anal.py");
      
      // Create the Python process
      const pythonProcess = spawn("python3", ["-c", `
import sys
import json
import os
sys.path.append('${path.join(__dirname, "../app")}')

try:
    from utils.scoring import score_all_nutrients
    from utils.context import build_context
    from utils.data_cleaning import clean_answers
    
    # Read input from stdin
    input_data = sys.stdin.read()
    quiz_answers = json.loads(input_data)
    
    # Build context for analysis
    app_root = '${path.join(__dirname, "../app")}'
    context = build_context(app_root=app_root, nutrients=["Iron", "Zinc"])
    
    # Clean and analyze answers
    cleaned_answers = clean_answers(quiz_answers)
    results = score_all_nutrients(cleaned_answers, context)
    
    # Output results as JSON
    print(json.dumps(results))
    
except Exception as e:
    print(json.dumps({"error": str(e), "success": False}))
    sys.exit(1)
`]);

      let outputData = "";
      let errorData = "";

      // Collect output data
      pythonProcess.stdout.on("data", (data) => {
        outputData += data.toString();
      });

      // Collect error data
      pythonProcess.stderr.on("data", (data) => {
        errorData += data.toString();
      });

      // Handle process completion
      pythonProcess.on("close", (code) => {
        if (code === 0) {
          try {
            const result = JSON.parse(outputData);
            if (result.error) {
              reject(new Error(result.error));
            } else {
              resolve(result);
            }
          } catch (parseError) {
            reject(new Error(`Failed to parse Python output: ${parseError}`));
          }
        } else {
          reject(new Error(`Python process failed with code ${code}: ${errorData}`));
        }
      });

      // Handle process errors
      pythonProcess.on("error", (error) => {
        reject(new Error(`Failed to start Python process: ${error.message}`));
      });

      // Send quiz answers to Python process
      pythonProcess.stdin.write(JSON.stringify(quizAnswers));
      pythonProcess.stdin.end();

    } catch (error) {
      reject(error);
    }
  });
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
      const quizAnswers = req.body;
      
      // Call Python analysis system
      const analysisResult = await runNutritionalAnalysis(quizAnswers);
      
      // Save the analysis results
      const quizData = insertQuizResponseSchema.parse({
        ...quizAnswers,
        analysisResults: analysisResult
      });
      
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
