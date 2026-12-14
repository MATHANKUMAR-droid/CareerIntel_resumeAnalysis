-- Optional PostgreSQL pgvector migration for 384-dimensional sentence embeddings.
-- Run after postgres/round2_schema.sql. No FAISS or ChromaDB is required.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS claim_embeddings_vector (
    embedding_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    claim_id UUID NOT NULL,
    user_id TEXT NOT NULL,
    embedding vector(384) NOT NULL,
    model_name TEXT NOT NULL DEFAULT 'sentence-transformers/all-MiniLM-L6-v2',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    FOREIGN KEY (claim_id, user_id)
        REFERENCES career_claims (claim_id, user_id)
        ON DELETE CASCADE,
    UNIQUE (claim_id, model_name)
);

CREATE INDEX IF NOT EXISTS claim_embeddings_vector_hnsw
ON claim_embeddings_vector
USING hnsw (embedding vector_cosine_ops);
