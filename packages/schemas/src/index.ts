/**
 * SynBio Cloud Schemas
 * 
 * This package provides shared Zod schemas and TypeScript types
 * for the SynBio Cloud platform. All schemas are designed to be
 * safe and abstract - they never expose detailed wet-lab protocols
 * or sensitive biological information to end users.
 */

// T2D (Text-to-Design) schemas
export * from './t2d';

// Design schemas
export * from './design';

// Simulation schemas
export * from './simulation';

// Experiment schemas
export * from './experiment';

// Audit and logging schemas
export * from './audit';

// Common utility types
export type UUID = string;
export type Timestamp = string;
export type JSONValue = string | number | boolean | null | JSONValue[] | { [key: string]: JSONValue };

// Common validation helpers
export const UUIDSchema = z.string().uuid();
export const TimestampSchema = z.string().datetime();
export const JSONValueSchema = z.any(); // More specific validation can be added as needed

import { z } from 'zod';



