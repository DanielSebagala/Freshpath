import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { insertQuizResponseSchema } from "@shared/schema";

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

  // put additional application routes here
  // prefix all routes with /api

  // use storage to perform CRUD operations on the storage interface
  // e.g. storage.insertUser(user) or storage.getUserByUsername(username)

  const httpServer = createServer(app);

  return httpServer;
}
