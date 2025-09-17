#!/usr/bin/env python3
"""
Initialize SynBio Cloud database on AWS RDS
"""

import os
import sys
import psycopg2
from sqlalchemy import create_engine, text
import structlog

logger = structlog.get_logger()

# Database connection details
RDS_ENDPOINT = "synbio-cloud-dev-db.c2xsus2osc4g.us-east-1.rds.amazonaws.com"
DB_USER = "synbio"
DB_PASSWORD = "password"
DB_NAME = "synbio"
DB_PORT = 5432

def create_database():
    """Create database if it doesn't exist"""
    try:
        # Connect to default postgres database
        conn = psycopg2.connect(
            host=RDS_ENDPOINT,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database="postgres"
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}'")
        exists = cursor.fetchone()
        
        if not exists:
            logger.info(f"Creating database: {DB_NAME}")
            cursor.execute(f"CREATE DATABASE {DB_NAME}")
            logger.info("Database created successfully")
        else:
            logger.info("Database already exists")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        logger.error(f"Error creating database: {e}")
        raise

def create_tables():
    """Create basic tables"""
    try:
        # Connect to the synbio database
        engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{RDS_ENDPOINT}:{DB_PORT}/{DB_NAME}")
        
        with engine.connect() as conn:
            # Create basic tables
            tables_sql = """
            -- Users table
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Projects table
            CREATE TABLE IF NOT EXISTS projects (
                id SERIAL PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                user_id INTEGER REFERENCES users(id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Designs table
            CREATE TABLE IF NOT EXISTS designs (
                id SERIAL PRIMARY KEY,
                design_id VARCHAR(255) UNIQUE NOT NULL,
                project_id INTEGER REFERENCES projects(id),
                goal TEXT NOT NULL,
                target_protein VARCHAR(255),
                host_organism VARCHAR(255),
                expression_system VARCHAR(255),
                safety_level VARCHAR(50),
                estimated_yield VARCHAR(100),
                complexity_score FLOAT,
                design_notes TEXT[],
                safety_assessment JSONB,
                recommendations TEXT[],
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Simulations table
            CREATE TABLE IF NOT EXISTS simulations (
                id SERIAL PRIMARY KEY,
                simulation_id VARCHAR(255) UNIQUE NOT NULL,
                design_id VARCHAR(255) REFERENCES designs(design_id),
                simulation_type VARCHAR(100) NOT NULL,
                status VARCHAR(50) DEFAULT 'queued',
                results JSONB,
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Experiments table
            CREATE TABLE IF NOT EXISTS experiments (
                id SERIAL PRIMARY KEY,
                experiment_id VARCHAR(255) UNIQUE NOT NULL,
                design_id VARCHAR(255) REFERENCES designs(design_id),
                vendor_job_id VARCHAR(255),
                experiment_type VARCHAR(100) NOT NULL,
                specifications JSONB,
                status VARCHAR(50) DEFAULT 'submitted',
                safety_approval_required BOOLEAN DEFAULT FALSE,
                estimated_duration_hours INTEGER,
                cost_estimate DECIMAL(10,2),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            
            -- Results table
            CREATE TABLE IF NOT EXISTS results (
                id SERIAL PRIMARY KEY,
                result_id VARCHAR(255) UNIQUE NOT NULL,
                design_id VARCHAR(255) REFERENCES designs(design_id),
                result_type VARCHAR(50) NOT NULL,
                status VARCHAR(50) NOT NULL,
                summary TEXT,
                metrics JSONB,
                files_uri TEXT[],
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP
            );
            
            -- Audit log table
            CREATE TABLE IF NOT EXISTS audit_logs (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                design_id VARCHAR(255),
                project_id INTEGER,
                action VARCHAR(100) NOT NULL,
                details JSONB,
                safety_risk VARCHAR(50),
                safety_flags TEXT[],
                model_version VARCHAR(50),
                reviewer_id VARCHAR(255)
            );
            
            -- Create indexes
            CREATE INDEX IF NOT EXISTS idx_designs_design_id ON designs(design_id);
            CREATE INDEX IF NOT EXISTS idx_designs_project_id ON designs(project_id);
            CREATE INDEX IF NOT EXISTS idx_simulations_design_id ON simulations(design_id);
            CREATE INDEX IF NOT EXISTS idx_experiments_design_id ON experiments(design_id);
            CREATE INDEX IF NOT EXISTS idx_results_design_id ON results(design_id);
            CREATE INDEX IF NOT EXISTS idx_audit_logs_design_id ON audit_logs(design_id);
            CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit_logs(timestamp);
            """
            
            logger.info("Creating database tables...")
            conn.execute(text(tables_sql))
            conn.commit()
            logger.info("Tables created successfully")
            
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        raise

def test_connection():
    """Test database connection"""
    try:
        engine = create_engine(f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{RDS_ENDPOINT}:{DB_PORT}/{DB_NAME}")
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            test_value = result.fetchone()[0]
            
            if test_value == 1:
                logger.info("Database connection test successful")
                return True
            else:
                logger.error("Database connection test failed")
                return False
                
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False

def main():
    """Main initialization function"""
    logger.info("Starting database initialization...")
    
    try:
        # Test connection first
        if not test_connection():
            logger.error("Cannot connect to database. Please check:")
            logger.error("1. RDS instance is running")
            logger.error("2. Security groups allow port 5432")
            logger.error("3. Database credentials are correct")
            sys.exit(1)
        
        # Create database
        create_database()
        
        # Create tables
        create_tables()
        
        # Final test
        if test_connection():
            logger.info("✅ Database initialization completed successfully!")
            logger.info(f"Database: {RDS_ENDPOINT}:{DB_PORT}/{DB_NAME}")
        else:
            logger.error("❌ Database initialization failed")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()



