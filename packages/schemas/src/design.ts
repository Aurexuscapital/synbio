import { z } from 'zod';

/**
 * Design schemas for biological designs and their representations
 */

export const DesignStatusSchema = z.enum([
  "draft",
  "validated", 
  "simulating",
  "simulated",
  "experimenting",
  "completed",
  "failed",
  "archived"
]);

export const DesignSchema = z.object({
  id: z.string().uuid(),
  project_id: z.string().uuid(),
  target: z.string().min(1),
  host: z.string().min(1),
  constraints_json: z.record(z.any()),
  version: z.number().int().positive(),
  status: DesignStatusSchema,
  created_at: z.string().datetime(),
  updated_at: z.string().datetime()
});

export const DesignCreateSchema = z.object({
  project_id: z.string().uuid(),
  target: z.string().min(1),
  host: z.string().min(1),
  constraints_json: z.record(z.any()).optional().default({})
});

export const DesignUpdateSchema = z.object({
  target: z.string().min(1).optional(),
  host: z.string().min(1).optional(),
  constraints_json: z.record(z.any()).optional(),
  status: DesignStatusSchema.optional()
});

// Type exports
export type DesignStatus = z.infer<typeof DesignStatusSchema>;
export type Design = z.infer<typeof DesignSchema>;
export type DesignCreate = z.infer<typeof DesignCreateSchema>;
export type DesignUpdate = z.infer<typeof DesignUpdateSchema>;

// JSON Schema exports
export const DesignJSONSchema = DesignSchema._def;
export const DesignCreateJSONSchema = DesignCreateSchema._def;
export const DesignUpdateJSONSchema = DesignUpdateSchema._def;



