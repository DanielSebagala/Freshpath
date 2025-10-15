import { drizzle } from "drizzle-orm/postgres-js";
import postgres from "postgres";
import * as schema from "@shared/schema";

// Database connection wrapper that handles missing DATABASE_URL gracefully
export class DatabaseConnection {
  private db: ReturnType<typeof drizzle> | null = null;
  private sql: ReturnType<typeof postgres> | null = null;
  private isAvailable: boolean = false;

  constructor() {
    this.initializeConnection();
  }

  private initializeConnection() {
    try {
      const databaseUrl = process.env.DATABASE_URL;
      
      if (!databaseUrl) {
        console.warn("DATABASE_URL not found. Running in memory-only mode.");
        this.isAvailable = false;
        return;
      }

      // Validate URL format
      try {
        new URL(databaseUrl);
      } catch (error) {
        console.warn("Invalid DATABASE_URL format. Running in memory-only mode.");
        this.isAvailable = false;
        return;
      }

      // Use standard PostgreSQL connection with postgres-js driver
      this.sql = postgres(databaseUrl);
      this.db = drizzle(this.sql, { schema });
      this.isAvailable = true;
      console.log("Database connection established successfully.");
    } catch (error) {
      console.warn("Failed to establish database connection:", error);
      this.isAvailable = false;
    }
  }

  public isDatabaseAvailable(): boolean {
    return this.isAvailable;
  }

  public getDatabase() {
    if (!this.db || !this.isAvailable) {
      throw new Error("Database is not available. Application is running in memory-only mode.");
    }
    return this.db;
  }

  public async testConnection(): Promise<boolean> {
    if (!this.isAvailable || !this.db) {
      return false;
    }

    try {
      // Simple query to test connection
      await this.db.select().from(schema.users).limit(1);
      return true;
    } catch (error) {
      console.warn("Database connection test failed:", error);
      this.isAvailable = false;
      return false;
    }
  }
}

// Export a singleton instance
export const databaseConnection = new DatabaseConnection();