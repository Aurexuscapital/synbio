"""
Main Prefect worker application
"""

import structlog
from prefect import serve
from flows import simulate_flow, experiment_flow

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

if __name__ == "__main__":
    logger.info("Starting SynBio Cloud Prefect worker")
    
    # Serve the flows
    serve(
        simulate_flow.to_deployment(name="simulate-flow"),
        experiment_flow.to_deployment(name="experiment-flow"),
        limit=10,  # Maximum number of concurrent runs
    )



