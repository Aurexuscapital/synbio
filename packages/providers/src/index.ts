/**
 * SynBio Cloud Providers
 * 
 * This package provides interfaces and implementations for all external
 * service providers used by the SynBio Cloud platform. All providers
 * are designed to be swappable and mockable for testing.
 */

// Export interfaces
export * from './interfaces';

// Export mock implementations
export * from './mocks';

// Export real provider adapters
export * from './adapters';

// Provider factory for easy instantiation
export class ProviderFactory {
  static createLLMProvider(type: 'openai' | 'anthropic' | 'mock', config: any) {
    switch (type) {
      case 'openai':
        return new (require('./adapters').OpenAILLMProvider)(config.apiKey, config.model);
      case 'anthropic':
        return new (require('./adapters').AnthropicLLMProvider)(config.apiKey, config.model);
      case 'mock':
        return new (require('./mocks').MockLLMProvider)();
      default:
        throw new Error(`Unknown LLM provider type: ${type}`);
    }
  }

  static createStructureProvider(type: 'esmfold' | 'openfold' | 'mock', config: any) {
    switch (type) {
      case 'esmfold':
        return new (require('./adapters').ESMFoldStructureProvider)(config.endpoint, config.apiKey);
      case 'openfold':
        return new (require('./adapters').OpenFoldStructureProvider)(config.endpoint, config.apiKey);
      case 'mock':
        return new (require('./mocks').MockStructureProvider)();
      default:
        throw new Error(`Unknown structure provider type: ${type}`);
    }
  }

  static createMetabolicProvider(type: 'cobrapy' | 'mock', config: any) {
    switch (type) {
      case 'cobrapy':
        return new (require('./adapters').COBRAPyMetabolicProvider)(config.modelPath);
      case 'mock':
        return new (require('./mocks').MockMetabolicProvider)();
      default:
        throw new Error(`Unknown metabolic provider type: ${type}`);
    }
  }

  static createSafetyProvider(type: 'custom' | 'mock', config: any) {
    switch (type) {
      case 'custom':
        return new (require('./adapters').CustomSafetyProvider)(config.rulesPath);
      case 'mock':
        return new (require('./mocks').MockSafetyProvider)();
      default:
        throw new Error(`Unknown safety provider type: ${type}`);
    }
  }

  static createLabProvider(type: 'ecl' | 'strateos' | 'mock', config: any) {
    switch (type) {
      case 'ecl':
        return new (require('./adapters').ECLabProvider)(config.apiKey, config.baseUrl);
      case 'strateos':
        return new (require('./adapters').StrateosLabProvider)(config.apiKey, config.baseUrl);
      case 'mock':
        return new (require('./mocks').MockLabProvider)();
      default:
        throw new Error(`Unknown lab provider type: ${type}`);
    }
  }

  static createBillingProvider(type: 'stripe' | 'mock', config: any) {
    switch (type) {
      case 'stripe':
        return new (require('./adapters').StripeBillingProvider)(config.apiKey, config.webhookSecret);
      case 'mock':
        return new (require('./mocks').MockBillingProvider)();
      default:
        throw new Error(`Unknown billing provider type: ${type}`);
    }
  }
}



