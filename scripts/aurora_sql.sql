-- Enable the pgvector extension for vector similarity search
CREATE EXTENSION IF NOT EXISTS vector;

-- Create schema for Bedrock integration
CREATE SCHEMA IF NOT EXISTS bedrock_integration;

-- Create the table for storing embeddings
CREATE TABLE IF NOT EXISTS bedrock_integration.bedrock_kb (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    embedding VECTOR(1536),
    chunks TEXT,
    metadata JSONB
);

-- Create an index on the vector column for faster similarity searches
CREATE INDEX IF NOT EXISTS bedrock_kb_embedding_idx 
ON bedrock_integration.bedrock_kb 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Grant necessary permissions
GRANT USAGE ON SCHEMA bedrock_integration TO PUBLIC;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA bedrock_integration TO PUBLIC;