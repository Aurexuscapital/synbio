import { z } from 'zod';

/**
 * Simulation schemas for in-silico experiments
 */

export const SimulationKindSchema = z.enum([
  "structure",
  "flux",
  "docking",
  "stability",
  "expression"
]);

export const SimulationStatusSchema = z.enum([
  "pending",
  "running", 
  "completed",
  "failed",
  "cancelled"
]);

export const SimulationSchema = z.object({
  id: z.string().uuid(),
  design_id: z.string().uuid(),
  kind: SimulationKindSchema,
  params_json: z.record(z.any()),
  status: SimulationStatusSchema,
  files_uri: z.string().url().optional(),
  metrics_json: z.record(z.any()).optional(),
  created_at: z.string().datetime(),
  completed_at: z.string().datetime().optional()
});

export const SimulationCreateSchema = z.object({
  design_id: z.string().uuid(),
  kind: SimulationKindSchema,
  params_json: z.record(z.any()).optional().default({})
});

export const SimulationResultSchema = z.object({
  simulation_id: z.string().uuid(),
  files_uri: z.string().url(),
  metrics_json: z.record(z.any()),
  status: SimulationStatusSchema,
  completed_at: z.string().datetime()
});

// Type exports
export type SimulationKind = z.infer<typeof SimulationKindSchema>;
export type SimulationStatus = z.infer<typeof SimulationStatusSchema>;
export type Simulation = z.infer<typeof SimulationSchema>;
export type SimulationCreate = z.infer<typeof SimulationCreateSchema>;
export type SimulationResult = z.infer<typeof SimulationResultSchema>;

// JSON Schema exports
export const SimulationJSONSchema = SimulationSchema._def;
export const SimulationCreateJSONSchema = SimulationCreateSchema._def;
export const SimulationResultJSONSchema = SimulationResultSchema._def;



