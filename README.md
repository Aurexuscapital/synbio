# SynBio Cloud - AWS for Biology Platform

A production-grade platform that enables users to:
1. Enter goals via Text-to-Design (T2D)
2. Run in-silico simulations
3. Dispatch wetlab experiments via API to external providers
4. Receive and visualize results
5. Iterate with AI suggestions
6. Optionally list successful designs in a marketplace

## 🚨 Safety & Policy

**CRITICAL**: This platform does NOT reveal step-by-step wet-lab protocols to end users. All experimental protocols are handled internally and only abstract results are presented to users.

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Local Development

1. **Clone and setup**:
   ```bash
   git clone <repo-url>
   cd synbio-cloud
   cp .env.example .env
   ```

2. **Configure environment**:
   Edit `.env` and add your API keys:
   ```bash
   # Required for T2D functionality
   LLM_API_KEY=your_openai_or_anthropic_key
   
   # Optional - for real lab providers
   LAB_API_KEY=your_lab_provider_key
   ```

3. **Start all services**:
   ```bash
   docker compose up
   ```

4. **Access the application**:
   - Web UI: http://localhost:3000
   - API: http://localhost:8080
   - API Docs: http://localhost:8080/docs

### Demo Workflow

1. **Create Account**: Register at http://localhost:3000/login
2. **Create Project**: Go to Projects → Create New
3. **Text-to-Design**: Enter a biological goal like "Create a protein that produces insulin"
4. **Run Simulations**: Click "Simulate" to run structure and metabolic checks
5. **Dispatch Experiment**: (Mock mode) Click "Run Experiment" to simulate lab work
6. **View Results**: See results in the Results tab with lineage tracking

## Architecture

```
synbio-cloud/
├── apps/
│   ├── web/          # Next.js 14 frontend
│   ├── api/          # FastAPI backend
│   └── worker/       # Prefect worker flows
├── packages/
│   ├── sdk/          # TypeScript API client
│   ├── schemas/      # Zod schemas and validation
│   └── providers/    # Provider interfaces and mocks
├── infra/
│   ├── docker/       # Docker configuration
│   └── terraform/    # AWS infrastructure
└── .env.example      # Environment template
```

## Provider Configuration

The platform supports pluggable providers for different services:

### LLM Providers
- `LLM_PROVIDER=openai` (default)
- `LLM_PROVIDER=anthropic`
- `LLM_PROVIDER=vertex`

### Lab Providers
- `LAB_PROVIDER=mock` (default - for testing)
- `LAB_PROVIDER=ecl` (Emerald Cloud Lab)
- `LAB_PROVIDER=strateos` (Strateos)

### Structure Prediction
- `STRUCTURE_PROVIDER=openfold`
- `STRUCTURE_PROVIDER=esmfold`
- `STRUCTURE_PROVIDER=custom`

## Safety Features

- **Content Filtering**: All T2D requests are screened for biosecurity risks
- **Human Review**: High-risk requests require manual approval
- **Audit Logging**: All actions are logged for compliance
- **No Protocol Exposure**: Wet-lab protocols are never shown to end users

## Development

### Backend (FastAPI)
```bash
cd apps/api
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

### Frontend (Next.js)
```bash
cd apps/web
npm install
npm run dev
```

### Worker (Prefect)
```bash
cd apps/worker
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
prefect server start
prefect worker start --pool default-agent-pool
```

## Deployment

### Phase 1 (Alpha) - AWS
1. Configure AWS credentials
2. Update `infra/terraform/variables.tf`
3. Deploy infrastructure:
   ```bash
   cd infra/terraform
   terraform init
   terraform plan
   terraform apply
   ```

### Phase 2 (Production)
- Add WAF and advanced security
- Implement cross-region replication
- Add monitoring and alerting
- Scale with load balancers

## API Keys Required

| Service | Environment Variable | Required For |
|---------|---------------------|--------------|
| OpenAI/Anthropic | `LLM_API_KEY` | Text-to-Design |
| Lab Provider | `LAB_API_KEY` | Real experiments |
| Stripe | `STRIPE_KEY` | Billing |
| Auth0 | `JWT_ISSUER` | Authentication |

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Add your license here]

## Support

For questions or issues:
- Create an issue in this repository
- Check the documentation in `/docs`
- Review the API documentation at `/docs` when running locally



