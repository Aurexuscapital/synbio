/**
 * Mock implementations of all provider interfaces
 * 
 * These mocks are used for testing and development.
 * They simulate realistic responses without making external API calls.
 */

import { 
  LLMProvider, 
  StructureProvider, 
  MetabolicProvider, 
  SafetyProvider, 
  LabProvider, 
  BillingProvider 
} from './interfaces';
import { T2DOutput } from '@synbio-cloud/schemas';

/**
 * Mock LLM Provider
 * Simulates text-to-design parsing with realistic responses
 */
export class MockLLMProvider implements LLMProvider {
  async parseT2D(prompt: string): Promise<T2DOutput> {
    // Simulate processing delay
    await new Promise(resolve => setTimeout(resolve, 1000));

    // Generate mock T2D output based on prompt keywords
    const isHighRisk = prompt.toLowerCase().includes('pathogen') || 
                      prompt.toLowerCase().includes('toxin') ||
                      prompt.toLowerCase().includes('weapon');

    return {
      project_id: 'mock-project-id',
      intent: {
        target: this.extractTarget(prompt),
        host: this.extractHost(prompt),
        constraints: this.extractConstraints(prompt)
      },
      designs: [
        {
          design_id: 'mock-design-1',
          representation: 'ABSTRACT_REFERENCE_ONLY',
          features: ['Signal peptide', 'Secretion tag', 'Stability domain'],
          notes: 'Generated design with enhanced expression and stability'
        }
      ],
      simulations: [
        { type: 'structure_check', status: 'pending' },
        { type: 'metabolic_flux', status: 'pending' }
      ],
      risk: {
        biosecurity: isHighRisk ? 'review' : 'low',
        flags: isHighRisk ? ['Potential pathogenicity concerns'] : []
      },
      next_actions: ['run_simulations', 'safety_review']
    };
  }

  async summarizeResults(data: Record<string, any>): Promise<string> {
    return `Simulation completed successfully. Key metrics: confidence=${data.confidence || 0.85}, 
            stability=${data.stability || 'high'}, expression=${data.expression || 'moderate'}`;
  }

  private extractTarget(prompt: string): string {
    // Simple keyword extraction for demo
    if (prompt.toLowerCase().includes('insulin')) return 'insulin production';
    if (prompt.toLowerCase().includes('antibody')) return 'antibody generation';
    if (prompt.toLowerCase().includes('enzyme')) return 'enzyme synthesis';
    return 'protein expression';
  }

  private extractHost(prompt: string): string {
    if (prompt.toLowerCase().includes('e.coli')) return 'E. coli';
    if (prompt.toLowerCase().includes('yeast')) return 'S. cerevisiae';
    if (prompt.toLowerCase().includes('mammalian')) return 'HEK293';
    return 'E. coli';
  }

  private extractConstraints(prompt: string): Record<string, any> {
    const constraints: Record<string, any> = {};
    if (prompt.toLowerCase().includes('high yield')) constraints.yield = 'high';
    if (prompt.toLowerCase().includes('low cost')) constraints.cost = 'low';
    if (prompt.toLowerCase().includes('fast')) constraints.speed = 'fast';
    return constraints;
  }
}

/**
 * Mock Structure Provider
 * Simulates protein structure prediction
 */
export class MockStructureProvider implements StructureProvider {
  async predict(sequenceOrRef: string, options?: Record<string, any>): Promise<{
    filesUri: string;
    metrics: Record<string, any>;
    confidence: number;
  }> {
    await new Promise(resolve => setTimeout(resolve, 2000)); // Simulate processing

    return {
      filesUri: `s3://mock-bucket/structures/${Date.now()}.pdb`,
      metrics: {
        confidence: 0.85,
        rmsd: 1.2,
        coverage: 0.95,
        quality: 'high'
      },
      confidence: 0.85
    };
  }
}

/**
 * Mock Metabolic Provider
 * Simulates metabolic flux analysis
 */
export class MockMetabolicProvider implements MetabolicProvider {
  async flux(modelName: string, inputs: Record<string, any>): Promise<{
    filesUri: string;
    metrics: Record<string, any>;
    fluxes: Record<string, number>;
  }> {
    await new Promise(resolve => setTimeout(resolve, 1500)); // Simulate processing

    return {
      filesUri: `s3://mock-bucket/flux/${Date.now()}.json`,
      metrics: {
        objective_value: 0.75,
        growth_rate: 0.5,
        yield: 0.8
      },
      fluxes: {
        'glucose_uptake': 10.0,
        'product_formation': 7.5,
        'biomass_formation': 2.5
      }
    };
  }
}

/**
 * Mock Safety Provider
 * Simulates biosecurity assessment
 */
export class MockSafetyProvider implements SafetyProvider {
  async assess(t2dJson: T2DOutput): Promise<{
    risk: 'low' | 'review' | 'block';
    flags: string[];
    reasoning: string;
  }> {
    // Simple risk assessment based on keywords
    const target = t2dJson.intent.target.toLowerCase();
    const flags: string[] = [];
    let risk: 'low' | 'review' | 'block' = 'low';

    if (target.includes('pathogen') || target.includes('virus')) {
      risk = 'block';
      flags.push('Potential pathogenicity');
    } else if (target.includes('toxin') || target.includes('poison')) {
      risk = 'review';
      flags.push('Toxic potential');
    } else if (target.includes('weapon') || target.includes('military')) {
      risk = 'block';
      flags.push('Dual-use concern');
    }

    return {
      risk,
      flags,
      reasoning: `Assessed target "${t2dJson.intent.target}" for biosecurity risks`
    };
  }
}

/**
 * Mock Lab Provider
 * Simulates wet-lab experiment dispatch
 */
export class MockLabProvider implements LabProvider {
  private jobs = new Map<string, any>();

  async runExperiment(designId: string, opaqueProtocol: Record<string, any>): Promise<string> {
    const jobId = `mock-job-${Date.now()}`;
    
    // Store job info
    this.jobs.set(jobId, {
      designId,
      status: 'pending',
      createdAt: new Date(),
      protocol: opaqueProtocol
    });

    // Simulate async processing
    setTimeout(() => {
      this.jobs.set(jobId, {
        ...this.jobs.get(jobId),
        status: 'running',
        startedAt: new Date()
      });
    }, 1000);

    setTimeout(() => {
      this.jobs.set(jobId, {
        ...this.jobs.get(jobId),
        status: 'completed',
        completedAt: new Date(),
        results: {
          filesUri: `s3://mock-bucket/results/${jobId}.zip`,
          metrics: {
            success: true,
            yield: 0.75,
            purity: 0.95
          },
          passed: true
        }
      });
    }, 10000); // Complete after 10 seconds

    return jobId;
  }

  async parseWebhook(payload: Record<string, any>): Promise<{
    jobId: string;
    status: 'completed' | 'failed' | 'running';
    results?: {
      filesUri: string;
      metrics: Record<string, any>;
      passed: boolean;
    };
  }> {
    const jobId = payload.job_id || payload.jobId;
    const job = this.jobs.get(jobId);
    
    if (!job) {
      throw new Error(`Job ${jobId} not found`);
    }

    return {
      jobId,
      status: job.status === 'completed' ? 'completed' : 
              job.status === 'failed' ? 'failed' : 'running',
      results: job.results
    };
  }

  async getStatus(jobId: string): Promise<{
    status: 'pending' | 'running' | 'completed' | 'failed';
    progress?: number;
    message?: string;
  }> {
    const job = this.jobs.get(jobId);
    
    if (!job) {
      throw new Error(`Job ${jobId} not found`);
    }

    let progress: number | undefined;
    let message: string | undefined;

    switch (job.status) {
      case 'pending':
        progress = 0;
        message = 'Experiment queued';
        break;
      case 'running':
        progress = 50;
        message = 'Experiment in progress';
        break;
      case 'completed':
        progress = 100;
        message = 'Experiment completed successfully';
        break;
      case 'failed':
        progress = 0;
        message = 'Experiment failed';
        break;
    }

    return { status: job.status, progress, message };
  }
}

/**
 * Mock Billing Provider
 * Simulates usage tracking and billing
 */
export class MockBillingProvider implements BillingProvider {
  private usage = new Map<string, any>();

  async recordUsage(
    orgId: string,
    usageType: 't2d' | 'simulation' | 'experiment' | 'storage',
    amount: number,
    metadata?: Record<string, any>
  ): Promise<void> {
    const key = `${orgId}-${usageType}`;
    const current = this.usage.get(key) || { count: 0, total: 0 };
    
    this.usage.set(key, {
      count: current.count + 1,
      total: current.total + amount,
      lastUpdated: new Date(),
      metadata: { ...current.metadata, ...metadata }
    });
  }

  async getUsage(orgId: string, period: { start: Date; end: Date }): Promise<{
    t2dCalls: number;
    simMinutes: number;
    experimentsDispatched: number;
    storageBytes: number;
    totalCost: number;
  }> {
    // Mock usage data
    return {
      t2dCalls: 10,
      simMinutes: 120,
      experimentsDispatched: 3,
      storageBytes: 1024 * 1024 * 100, // 100MB
      totalCost: 45.50
    };
  }
}



