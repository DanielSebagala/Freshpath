import { sql } from "drizzle-orm";
import { pgTable, text, varchar, jsonb, timestamp, decimal, integer, boolean } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

export const users = pgTable("users", {
  id: varchar("id").primaryKey().default(sql`gen_random_uuid()`),
  username: text("username").notNull().unique(),
  password: text("password").notNull(),
});

// Legacy table - keep for backwards compatibility
export const quizResponses = pgTable("quiz_responses", {
  id: varchar("id").primaryKey().default(sql`gen_random_uuid()`),
  responses: jsonb("responses").notNull(),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

// Comprehensive analytics table for investor-ready research data
export const nutritionalAssessments = pgTable("nutritional_assessments", {
  // Primary identifiers
  id: varchar("id").primaryKey().default(sql`gen_random_uuid()`),
  sessionId: varchar("session_id").notNull().default(sql`gen_random_uuid()`),
  
  // User Demographics (Research Segments)
  age: varchar("age", { length: 10 }),
  biologicalSex: varchar("biological_sex", { length: 20 }),
  raceEthnicity: varchar("race_ethnicity", { length: 50 }),
  region: varchar("region", { length: 30 }),
  goal: varchar("goal", { length: 30 }),
  
  // Dietary Profile (Key Research Variables)
  dietType: varchar("diet_type", { length: 30 }),
  redMeatFrequency: varchar("red_meat_frequency", { length: 30 }),
  oysterConsumption: varchar("oyster_consumption", { length: 30 }),
  phytateRichDiet: varchar("phytate_rich_diet", { length: 30 }),
  alcoholUse: varchar("alcohol_use", { length: 20 }),
  smoking: varchar("smoking", { length: 20 }),
  
  // Female-Specific Health Data (Critical for Iron Analysis)
  pregnancyStatus: varchar("pregnancy_status", { length: 20 }),
  postpartum12mo: varchar("postpartum_12mo", { length: 10 }),
  mensesFlow: varchar("menses_flow", { length: 20 }),
  mensesDurationDays: varchar("menses_duration_days", { length: 10 }),
  lactation: varchar("lactation", { length: 10 }),
  
  // Lifestyle & Health Factors
  exerciseLevel: varchar("exercise_level", { length: 30 }),
  sleepQuality: varchar("sleep_quality", { length: 20 }),
  stressLevel: varchar("stress_level", { length: 20 }),
  timeOutside: varchar("time_outside", { length: 20 }),
  hydration: varchar("hydration", { length: 30 }),
  sugarIntake: varchar("sugar_intake", { length: 20 }),
  
  // Medical History (Risk Multipliers)
  celiacOrIbd: boolean("celiac_or_ibd").default(false),
  chronicDiarrhea: boolean("chronic_diarrhea").default(false),
  bariatricSurgery: boolean("bariatric_surgery").default(false),
  giBleedHistory: boolean("gi_bleed_history").default(false),
  bloodDonation12mo: boolean("blood_donation_12mo").default(false),
  ppiUse: boolean("ppi_use").default(false),
  
  // Physical Symptoms (Multi-select arrays)
  physicalSymptoms: jsonb("physical_symptoms").$type<string[]>(),
  medicalHistory: jsonb("medical_history").$type<string[]>(),
  medicationUse: jsonb("medication_use").$type<string[]>(),
  favoriteFood: jsonb("favorite_foods").$type<string[]>(),
  cravings: jsonb("cravings").$type<string[]>(),
  fruitIntake: jsonb("fruit_intake").$type<string[]>(),
  vegetableIntake: jsonb("vegetable_intake").$type<string[]>(),
  supplementUse: jsonb("supplement_use").$type<string[]>(),
  nutrientGuess: jsonb("nutrient_guess").$type<string[]>(),
  
  // AI Analysis Results (Core Business Metrics)
  ironDeficiencyProbability: decimal("iron_deficiency_probability", { precision: 5, scale: 4 }),
  zincDeficiencyProbability: decimal("zinc_deficiency_probability", { precision: 5, scale: 4 }),
  vitaminDDeficiencyProbability: decimal("vitamin_d_deficiency_probability", { precision: 5, scale: 4 }),
  b12DeficiencyProbability: decimal("b12_deficiency_probability", { precision: 5, scale: 4 }),
  magnesiumDeficiencyProbability: decimal("magnesium_deficiency_probability", { precision: 5, scale: 4 }),
  calciumDeficiencyProbability: decimal("calcium_deficiency_probability", { precision: 5, scale: 4 }),
  folateDeficiencyProbability: decimal("folate_deficiency_probability", { precision: 5, scale: 4 }),
  vitaminCDeficiencyProbability: decimal("vitamin_c_deficiency_probability", { precision: 5, scale: 4 }),
  
  // Risk Categorization (Business Intelligence)
  highRiskNutrients: jsonb("high_risk_nutrients").$type<string[]>(), // >70% probability
  moderateRiskNutrients: jsonb("moderate_risk_nutrients").$type<string[]>(), // 30-70%
  lowRiskNutrients: jsonb("low_risk_nutrients").$type<string[]>(), // <30%
  
  // Activated Risk Factors (Research Gold Mine)
  ironRiskFactors: jsonb("iron_risk_factors").$type<string[]>(),
  zincRiskFactors: jsonb("zinc_risk_factors").$type<string[]>(),
  vitaminDRiskFactors: jsonb("vitamin_d_risk_factors").$type<string[]>(),
  b12RiskFactors: jsonb("b12_risk_factors").$type<string[]>(),
  
  // User Journey Analytics
  totalQuestionsAnswered: integer("total_questions_answered"),
  questionsSkipped: integer("questions_skipped"),
  completionTimeMinutes: decimal("completion_time_minutes", { precision: 5, scale: 2 }),
  
  // Metadata
  rawQuizResponses: jsonb("raw_quiz_responses").notNull(), // Backup of full form
  analysisVersion: varchar("analysis_version", { length: 50 }).default("v1.0"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});

export const insertUserSchema = createInsertSchema(users).pick({
  username: true,
  password: true,
});

export const insertQuizResponseSchema = createInsertSchema(quizResponses).pick({
  responses: true,
});

export const insertNutritionalAssessmentSchema = createInsertSchema(nutritionalAssessments).omit({
  id: true,
  sessionId: true,
  createdAt: true,
  updatedAt: true,
});

export type InsertUser = z.infer<typeof insertUserSchema>;
export type User = typeof users.$inferSelect;
export type InsertQuizResponse = z.infer<typeof insertQuizResponseSchema>;
export type QuizResponse = typeof quizResponses.$inferSelect;
export type InsertNutritionalAssessment = z.infer<typeof insertNutritionalAssessmentSchema>;
export type NutritionalAssessment = typeof nutritionalAssessments.$inferSelect;
