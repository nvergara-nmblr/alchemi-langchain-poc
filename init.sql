CREATE TABLE embeddings (
    id UUID PRIMARY KEY,
    embedding vector(384),
    owner TEXT,
    type TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);