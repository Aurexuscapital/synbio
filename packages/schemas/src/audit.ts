import { z } from 'zod';

/**
 * Audit and logging schemas for compliance and tracking
 */

export const AuditActionSchema = z.enum([
  "t2d_request",
  "t2d_approved", 
  "t2d_blocked",
  "simulation_started",
  "simulation_completed",
  "experiment_dispatched",
  "experiment_completed",
  "safety_review",
  "admin_override",
  "user_login",
  "user_logout"
]);

export const AuditLogSchema = z.object({
  id: z.string().uuid(),
  actor: z.string().describe("User ID or system identifier"),
  action: AuditActionSchema,
  payload_json: z.record(z.any()).describe("Action-specific data"),
  created_at: z.string().datetime(),
  ip_address: z.string().ip().optional(),
  user_agent: z.string().optional()
});

export const AuditLogCreateSchema = z.object({
  actor: z.string(),
  action: AuditActionSchema,
  payload_json: z.record(z.any()).optional().default({}),
  ip_address: z.string().ip().optional(),
  user_agent: z.string().optional()
});

// Job status events for real-time updates
export const JobStatusEventSchema = z.object({
  job_id: z.string(),
  job_type: z.enum(["simulation", "experiment"]),
  status: z.enum(["started", "progress", "completed", "failed"]),
  progress_percent: z.number().min(0).max(100).optional(),
  message: z.string().optional(),
  metadata: z.record(z.any()).optional(),
  timestamp: z.string().datetime()
});

// Type exports
export type AuditAction = z.infer<typeof AuditActionSchema>;
export type AuditLog = z.infer<typeof AuditLogSchema>;
export type AuditLogCreate = z.infer<typeof AuditLogCreateSchema>;
export type JobStatusEvent = z.infer<typeof JobStatusEventSchema>;

// JSON Schema exports
export const AuditLogJSONSchema = AuditLogSchema._def;
export const AuditLogCreateJSONSchema = AuditLogCreateSchema._def;
export const JobStatusEventJSONSchema = JobStatusEventSchema._def;



