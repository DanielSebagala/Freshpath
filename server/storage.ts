import { type User, type InsertUser, users, type QuizResponse, type InsertQuizResponse, quizResponses, type NutritionalAssessment, type InsertNutritionalAssessment, nutritionalAssessments } from "@shared/schema";
import { randomUUID } from "crypto";
import { eq } from "drizzle-orm";
import { databaseConnection } from "./database";

// modify the interface with any CRUD methods
// you might need

export interface IStorage {
  getUser(id: string): Promise<User | undefined>;
  getUserByUsername(username: string): Promise<User | undefined>;
  createUser(user: InsertUser): Promise<User>;
  createQuizResponse(quizResponse: InsertQuizResponse): Promise<QuizResponse>;
  createNutritionalAssessment(assessment: InsertNutritionalAssessment): Promise<NutritionalAssessment>;
}

export class MemStorage implements IStorage {
  private users: Map<string, User>;
  private quizResponses: Map<string, QuizResponse>;
  private nutritionalAssessments: Map<string, NutritionalAssessment>;

  constructor() {
    this.users = new Map();
    this.quizResponses = new Map();
    this.nutritionalAssessments = new Map();
  }

  async getUser(id: string): Promise<User | undefined> {
    return this.users.get(id);
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    return Array.from(this.users.values()).find(
      (user) => user.username === username,
    );
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    const id = randomUUID();
    const user: User = { ...insertUser, id };
    this.users.set(id, user);
    return user;
  }

  async createQuizResponse(insertQuizResponse: InsertQuizResponse): Promise<QuizResponse> {
    const id = randomUUID();
    const quizResponse: QuizResponse = { 
      ...insertQuizResponse, 
      id, 
      createdAt: new Date() 
    };
    this.quizResponses.set(id, quizResponse);
    return quizResponse;
  }

  async createNutritionalAssessment(insertAssessment: InsertNutritionalAssessment): Promise<NutritionalAssessment> {
    const id = randomUUID();
    const sessionId = randomUUID();
    const now = new Date();
    
    const assessment: NutritionalAssessment = {
      id,
      sessionId,
      createdAt: now,
      updatedAt: now,
      age: insertAssessment.age ?? null,
      biologicalSex: insertAssessment.biologicalSex ?? null,
      raceEthnicity: insertAssessment.raceEthnicity ?? null,
      region: insertAssessment.region ?? null,
      goal: insertAssessment.goal ?? null,
      dietType: insertAssessment.dietType ?? null,
      redMeatFrequency: insertAssessment.redMeatFrequency ?? null,
      oysterConsumption: insertAssessment.oysterConsumption ?? null,
      phytateRichDiet: insertAssessment.phytateRichDiet ?? null,
      alcoholUse: insertAssessment.alcoholUse ?? null,
      smoking: insertAssessment.smoking ?? null,
      pregnancyStatus: insertAssessment.pregnancyStatus ?? null,
      postpartum12mo: insertAssessment.postpartum12mo ?? null,
      mensesFlow: insertAssessment.mensesFlow ?? null,
      mensesDurationDays: insertAssessment.mensesDurationDays ?? null,
      lactation: insertAssessment.lactation ?? null,
      exerciseLevel: insertAssessment.exerciseLevel ?? null,
      sleepQuality: insertAssessment.sleepQuality ?? null,
      stressLevel: insertAssessment.stressLevel ?? null,
      timeOutside: insertAssessment.timeOutside ?? null,
      hydration: insertAssessment.hydration ?? null,
      sugarIntake: insertAssessment.sugarIntake ?? null,
      celiacOrIbd: insertAssessment.celiacOrIbd ?? false,
      chronicDiarrhea: insertAssessment.chronicDiarrhea ?? false,
      bariatricSurgery: insertAssessment.bariatricSurgery ?? false,
      giBleedHistory: insertAssessment.giBleedHistory ?? false,
      bloodDonation12mo: insertAssessment.bloodDonation12mo ?? false,
      ppiUse: insertAssessment.ppiUse ?? false,
      physicalSymptoms: (insertAssessment.physicalSymptoms ?? null) as string[] | null,
      medicalHistory: (insertAssessment.medicalHistory ?? null) as string[] | null,
      medicationUse: (insertAssessment.medicationUse ?? null) as string[] | null,
      favoriteFood: (insertAssessment.favoriteFood ?? null) as string[] | null,
      cravings: (insertAssessment.cravings ?? null) as string[] | null,
      fruitIntake: (insertAssessment.fruitIntake ?? null) as string[] | null,
      vegetableIntake: (insertAssessment.vegetableIntake ?? null) as string[] | null,
      supplementUse: (insertAssessment.supplementUse ?? null) as string[] | null,
      nutrientGuess: (insertAssessment.nutrientGuess ?? null) as string[] | null,
      ironDeficiencyProbability: insertAssessment.ironDeficiencyProbability ?? null,
      zincDeficiencyProbability: insertAssessment.zincDeficiencyProbability ?? null,
      vitaminDDeficiencyProbability: insertAssessment.vitaminDDeficiencyProbability ?? null,
      b12DeficiencyProbability: insertAssessment.b12DeficiencyProbability ?? null,
      magnesiumDeficiencyProbability: insertAssessment.magnesiumDeficiencyProbability ?? null,
      calciumDeficiencyProbability: insertAssessment.calciumDeficiencyProbability ?? null,
      folateDeficiencyProbability: insertAssessment.folateDeficiencyProbability ?? null,
      vitaminCDeficiencyProbability: insertAssessment.vitaminCDeficiencyProbability ?? null,
      highRiskNutrients: (insertAssessment.highRiskNutrients ?? null) as string[] | null,
      moderateRiskNutrients: (insertAssessment.moderateRiskNutrients ?? null) as string[] | null,
      lowRiskNutrients: (insertAssessment.lowRiskNutrients ?? null) as string[] | null,
      ironRiskFactors: (insertAssessment.ironRiskFactors ?? null) as string[] | null,
      zincRiskFactors: (insertAssessment.zincRiskFactors ?? null) as string[] | null,
      vitaminDRiskFactors: (insertAssessment.vitaminDRiskFactors ?? null) as string[] | null,
      b12RiskFactors: (insertAssessment.b12RiskFactors ?? null) as string[] | null,
      totalQuestionsAnswered: insertAssessment.totalQuestionsAnswered ?? null,
      questionsSkipped: insertAssessment.questionsSkipped ?? null,
      completionTimeMinutes: insertAssessment.completionTimeMinutes ?? null,
      rawQuizResponses: insertAssessment.rawQuizResponses,
      analysisVersion: insertAssessment.analysisVersion ?? "v1.0",
    };
    this.nutritionalAssessments.set(id, assessment);
    return assessment;
  }
}

export class DatabaseStorage implements IStorage {
  private memoryFallback: MemStorage;

  constructor() {
    this.memoryFallback = new MemStorage();
  }

  private async withFallback<T>(
    operation: () => Promise<T>,
    fallbackOperation: () => Promise<T>
  ): Promise<T> {
    if (!databaseConnection.isDatabaseAvailable()) {
      console.warn("Database not available, using memory storage fallback");
      return fallbackOperation();
    }

    try {
      return await operation();
    } catch (error) {
      console.warn("Database operation failed, falling back to memory storage:", error);
      return fallbackOperation();
    }
  }

  async getUser(id: string): Promise<User | undefined> {
    return this.withFallback(
      async () => {
        const db = databaseConnection.getDatabase();
        const result = await db.select().from(users).where(eq(users.id, id)).limit(1);
        return result[0];
      },
      () => this.memoryFallback.getUser(id)
    );
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    return this.withFallback(
      async () => {
        const db = databaseConnection.getDatabase();
        const result = await db.select().from(users).where(eq(users.username, username)).limit(1);
        return result[0];
      },
      () => this.memoryFallback.getUserByUsername(username)
    );
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    return this.withFallback(
      async () => {
        const db = databaseConnection.getDatabase();
        const result = await db.insert(users).values(insertUser).returning();
        return result[0];
      },
      () => this.memoryFallback.createUser(insertUser)
    );
  }

  async createQuizResponse(insertQuizResponse: InsertQuizResponse): Promise<QuizResponse> {
    return this.withFallback(
      async () => {
        const db = databaseConnection.getDatabase();
        const result = await db.insert(quizResponses).values(insertQuizResponse).returning();
        return result[0];
      },
      () => this.memoryFallback.createQuizResponse(insertQuizResponse)
    );
  }

  async createNutritionalAssessment(insertAssessment: InsertNutritionalAssessment): Promise<NutritionalAssessment> {
    return this.withFallback(
      async () => {
        const db = databaseConnection.getDatabase();
        const result = await db.insert(nutritionalAssessments).values(insertAssessment as any).returning();
        return result[0];
      },
      () => this.memoryFallback.createNutritionalAssessment(insertAssessment)
    );
  }
}

// Use database storage with memory fallback when available, otherwise use pure memory storage
export const storage = databaseConnection.isDatabaseAvailable() 
  ? new DatabaseStorage() 
  : new MemStorage();
