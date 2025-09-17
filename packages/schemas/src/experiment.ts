import { z } from 'zod';

/**
 * Experiment schemas for wet-lab experiments
 * Note: These schemas do NOT expose step-by-step protocols to users
 */

export const LabVendorSchema = z.enum([
  "mock",
  "ecl", 
  "strateos",
  "custom"
]);

export const ExperimentStatusSchema = z.enum([
  "pending",
  "approved",
  "running",
  "completed", 
  "failed",
  "cancelled"
]);

export const ExperimentSchema = z.object({
  id: z.string().uuid(),
  design_id: z.string().uuid(),
  lab_vendor: LabVendorSchema,
  protocol_json: z.record(z.any()).describe("Opaque protocol data - not exposed to users"),
  status: ExperimentStatusSchema,
  cost_cents: z.number().int().nonnegative(),
  vendor_job_id: z.string().optional(),
  created_at: z.string().datetime(),
  started_at: z.string().datetime().optional(),
  completed_at: z.string().datetime().optional()
});

export const ExperimentCreateSchema = z.object({
  design_id: z.string().uuid(),
  lab_vendor: LabVendorSchema,
  cost_cents: z.number().int().nonnegative()
});

export const ExperimentUpdateSchema = z.object({
  status: ExperimentStatusSchema.optional(),
  vendor_job_id: z.string().optional()
});

// Result schemas
export const ResultSchema = z.object({
  id: z.string().uuid(),
  experiment_id: z.string().uuid(),
  files_uri: z.string().url(),
  metrics_json: z.record(z.any()),
  passed: z.boolean(),
  created_at: z.string().datetime()
});

export const ResultCreateSchema = z.object({
  experiment_id: z.string().uuid(),
  files_uri: z.string().url(),
  metrics_json: z.record(z.any()),
  passed: z.boolean()
});

// Type exports
export type LabVendor = z.infer<typeof LabVendorSchema>;
export type ExperimentStatus = z.infer<typeof ExperimentStatusSchema>;
export type Experiment = z.infer<typeof ExperimentSchema>;
export type ExperimentCreate = z.infer<typeof ExperimentCreateSchema>;
export type ExperimentUpdate = z.infer<typeof ExperimentUpdateSchema>;
export type Result = z.infer<typeof ResultSchema>;
export type ResultCreate = z.infer<typeof ResultCreateSchema>;

// JSON Schema exports
export const ExperimentJSONSchema = ExperimentSchema._def;
export const ExperimentCreateJSONSchema = ExperimentCreateSchema._def;
export const ExperimentUpdateJSONSchema = ExperimentUpdateSchema._def;
export const ResultJSONSchema = ResultSchema._def;
export const ResultCreateJSONSchema = ResultCreateSchema._def;



