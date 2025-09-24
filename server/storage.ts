import { type User, type InsertUser, users, type QuizResponse, type InsertQuizResponse, quizResponses } from "@shared/schema";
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
}

export class MemStorage implements IStorage {
  private users: Map<string, User>;
  private quizResponses: Map<string, QuizResponse>;

  constructor() {
    this.users = new Map();
    this.quizResponses = new Map();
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
}

// Use database storage with memory fallback when available, otherwise use pure memory storage
export const storage = databaseConnection.isDatabaseAvailable() 
  ? new DatabaseStorage() 
  : new MemStorage();
