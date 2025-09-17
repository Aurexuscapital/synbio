import { z } from 'zod';

/**
 * Text-to-Design (T2D) schemas
 * These schemas define the safe, abstract representation of biological designs
 * that can be shared with users without exposing detailed protocols.
 */

export const T2DIntentSchema = z.object({
  target: z.string().min(1).describe("The biological target or function to achieve"),
  host: z.string().min(1).describe("The host organism or system"),
  constraints: z.record(z.any()).describe("Additional constraints and requirements")
});

export const T2DDesignSchema = z.object({
  design_id: z.string().uuid(),
  representation: z.literal("ABSTRACT_REFERENCE_ONLY"),
  features: z.array(z.string()).describe("High-level features like 'α-factor signal', 'secretion tag candidates'"),
  notes: z.string().describe("Design notes and rationale")
});

export const T2DSimulationSchema = z.object({
  type: z.enum(["structure_check", "metabolic_flux"]),
  status: z.enum(["pending", "ready", "running", "completed", "failed"])
});

export const T2DRiskSchema = z.object({
  biosecurity: z.enum(["low", "review", "block"]),
  flags: z.array(z.string()).describe("Risk flags and concerns")
});

export const T2DOutputSchema = z.object({
  project_id: z.string().uuid(),
  intent: T2DIntentSchema,
  designs: z.array(T2DDesignSchema),
  simulations: z.array(T2DSimulationSchema),
  risk: T2DRiskSchema,
  next_actions: z.array(z.string()).describe("Suggested next steps like 'run_simulations', 'safety_review', 'dispatch_to_lab'")
});

export const T2DRequestSchema = z.object({
  input_text: z.string().min(1).max(10000).describe("User's biological goal description"),
  project_id: z.string().uuid(),
  override_safety: z.boolean().optional().default(false).describe("Override safety review (admin only)")
});

// Type exports
export type T2DIntent = z.infer<typeof T2DIntentSchema>;
export type T2DDesign = z.infer<typeof T2DDesignSchema>;
export type T2DSimulation = z.infer<typeof T2DSimulationSchema>;
export type T2DRisk = z.infer<typeof T2DRiskSchema>;
export type T2DOutput = z.infer<typeof T2DOutputSchema>;
export type T2DRequest = z.infer<typeof T2DRequestSchema>;

// JSON Schema exports for API documentation
export const T2DOutputJSONSchema = T2DOutputSchema._def;
export const T2DRequestJSONSchema = T2DRequestSchema._def;



