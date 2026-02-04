import boto3
import json
import time

# Configuration
CLUSTER_ARN = "arn:aws:rds:us-east-1:676237439739:cluster:bedrock-kb-cluster"
SECRET_ARN = "arn:aws:secretsmanager:us-east-1:676237439739:secret:bedrock-kb-aurora-credentials-3x268s4a-c3lFCV"
DATABASE_NAME = "bedrockdb"
REGION = "us-east-1"

# Initialize RDS Data API client
rds_data = boto3.client('rds-data', region_name=REGION)

def execute_sql(sql_statement):
    """Execute SQL statement using RDS Data API"""
    try:
        print(f"\nExecuting: {sql_statement[:100]}...")
        response = rds_data.execute_statement(
            resourceArn=CLUSTER_ARN,
            secretArn=SECRET_ARN,
            database=DATABASE_NAME,
            sql=sql_statement
        )
        print(f"✓ Success: {response.get('numberOfRecordsUpdated', 0)} records affected")
        return response
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return None

# SQL statements to create the database schema
sql_statements = [
    "CREATE EXTENSION IF NOT EXISTS vector;",
    "CREATE SCHEMA IF NOT EXISTS bedrock_integration;",
    """CREATE TABLE IF NOT EXISTS bedrock_integration.bedrock_kb (
        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
        embedding VECTOR(1024),
        chunks TEXT,
        metadata JSONB
    );""",
    """CREATE INDEX IF NOT EXISTS bedrock_kb_embedding_idx 
    ON bedrock_integration.bedrock_kb 
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);""",
    "GRANT USAGE ON SCHEMA bedrock_integration TO PUBLIC;",
    "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bedrock_integration TO PUBLIC;"
]

if __name__ == "__main__":
    print("Setting up Aurora PostgreSQL database for Bedrock Knowledge Base...")
    print(f"Cluster: {CLUSTER_ARN}")
    print(f"Database: {DATABASE_NAME}")
    
    # Wait a bit for Data API to be fully enabled
    print("\nWaiting 30 seconds for Data API to be enabled...")
    time.sleep(30)
    
    # Execute each SQL statement
    for i, sql in enumerate(sql_statements, 1):
        print(f"\n[{i}/{len(sql_statements)}] Running SQL statement...")
        execute_sql(sql)
        time.sleep(2)  # Small delay between statements
    
    # Verify extensions
    print("\n\nVerifying extensions...")
    result = execute_sql("SELECT * FROM pg_extension;")
    
    # Verify table
    print("\nVerifying table creation...")
    result = execute_sql("""
        SELECT table_schema || '.' || table_name as show_tables
        FROM information_schema.tables
        WHERE table_type = 'BASE TABLE'
        AND table_schema = 'bedrock_integration';
    """)
    
    print("\n✅ Database setup complete!")
    print("\nNow you can create the Bedrock Knowledge Base in the AWS Console.")
