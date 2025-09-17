/**
 * Provider interfaces for SynBio Cloud
 * 
 * These interfaces define the contracts for different service providers
 * that can be plugged into the platform. All providers are designed
 * to be swappable and mockable for testing.
 */

import { T2DOutput, T2DRequest } from '@synbio-cloud/schemas';

/**
 * LLM Provider Interface
 * Handles text-to-design parsing and result summarization
 */
export interface LLMProvider {
  /**
   * Parse a text description into a structured T2D output
   * @param prompt User's biological goal description
   * @returns Structured T2D output with designs and risk assessment
   */
  parseT2D(prompt: string): Promise<T2DOutput>;

  /**
   * Summarize simulation or experiment results
   * @param data Raw results data
   * @returns Human-readable summary
   */
  summarizeResults(data: Record<string, any>): Promise<string>;
}

/**
 * Structure Prediction Provider Interface
 * Handles protein structure prediction and analysis
 */
export interface StructureProvider {
  /**
   * Predict protein structure from sequence or reference
   * @param sequenceOrRef Protein sequence or reference ID
   * @param options Prediction options
   * @returns Structure prediction results with files URI and metrics
   */
  predict(sequenceOrRef: string, options?: Record<string, any>): Promise<{
    filesUri: string;
    metrics: Record<string, any>;
    confidence: number;
  }>;
}

/**
 * Metabolic Modeling Provider Interface
 * Handles metabolic flux analysis and modeling
 */
export interface MetabolicProvider {
  /**
   * Run metabolic flux analysis
   * @param modelName Model identifier
   * @param inputs Input parameters for the model
   * @returns Flux analysis results
   */
  flux(modelName: string, inputs: Record<string, any>): Promise<{
    filesUri: string;
    metrics: Record<string, any>;
    fluxes: Record<string, number>;
  }>;
}

/**
 * Safety Provider Interface
 * Handles biosecurity and safety assessments
 */
export interface SafetyProvider {
  /**
   * Assess T2D request for safety risks
   * @param t2dJson Parsed T2D request data
   * @returns Safety assessment with risk level and flags
   */
  assess(t2dJson: T2DOutput): Promise<{
    risk: 'low' | 'review' | 'block';
    flags: string[];
    reasoning: string;
  }>;
}

/**
 * Lab Provider Interface
 * Handles wet-lab experiment dispatch and result collection
 */
export interface LabProvider {
  /**
   * Dispatch an experiment to a lab vendor
   * @param designId Design identifier
   * @param opaqueProtocol Opaque protocol data (not exposed to users)
   * @returns Vendor job ID for tracking
   */
  runExperiment(designId: string, opaqueProtocol: Record<string, any>): Promise<string>;

  /**
   * Parse webhook payload from lab vendor
   * @param payload Raw webhook payload
   * @returns Normalized result data
   */
  parseWebhook(payload: Record<string, any>): Promise<{
    jobId: string;
    status: 'completed' | 'failed' | 'running';
    results?: {
      filesUri: string;
      metrics: Record<string, any>;
      passed: boolean;
    };
  }>;

  /**
   * Get experiment status
   * @param jobId Vendor job ID
   * @returns Current status and progress
   */
  getStatus(jobId: string): Promise<{
    status: 'pending' | 'running' | 'completed' | 'failed';
    progress?: number;
    message?: string;
  }>;
}

/**
 * Billing Provider Interface
 * Handles usage tracking and billing
 */
export interface BillingProvider {
  /**
   * Record usage for billing
   * @param orgId Organization ID
   * @param usageType Type of usage (t2d, simulation, experiment, storage)
   * @param amount Usage amount
   * @param metadata Additional metadata
   */
  recordUsage(
    orgId: string,
    usageType: 't2d' | 'simulation' | 'experiment' | 'storage',
    amount: number,
    metadata?: Record<string, any>
  ): Promise<void>;

  /**
   * Get usage summary for an organization
   * @param orgId Organization ID
   * @param period Time period for usage
   * @returns Usage summary
   */
  getUsage(orgId: string, period: { start: Date; end: Date }): Promise<{
    t2dCalls: number;
    simMinutes: number;
    experimentsDispatched: number;
    storageBytes: number;
    totalCost: number;
  }>;
}



