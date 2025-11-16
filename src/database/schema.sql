-- Database schema for Computer Vision Automation Framework
-- PostgreSQL database schema for task management

-- Drop existing tables if they exist
DROP TABLE IF EXISTS tasks CASCADE;
DROP TABLE IF EXISTS nodes CASCADE;

-- Create the tasks table
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    credentials TEXT NOT NULL,
    progress INTEGER DEFAULT 0 CHECK (progress >= 0 AND progress <= 100),
    status TEXT DEFAULT 'pending',
    is_running BOOLEAN DEFAULT FALSE,
    is_ready BOOLEAN DEFAULT TRUE,
    is_post_processed BOOLEAN DEFAULT FALSE,
    is_completed BOOLEAN DEFAULT FALSE,
    node_name TEXT DEFAULT NULL,  -- Track which node is processing this task
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB DEFAULT '[]',  -- Store extracted data or metadata
    notes TEXT DEFAULT NULL
);

-- Create the nodes table for managing worker nodes
CREATE TABLE nodes (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    is_active BOOLEAN DEFAULT TRUE,
    last_heartbeat TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for fast queries
CREATE INDEX idx_tasks_progress_running ON tasks(progress, is_running);
CREATE INDEX idx_tasks_post_processing ON tasks(is_post_processed, progress, is_running);
CREATE INDEX idx_tasks_metadata ON tasks USING GIN(metadata);
CREATE INDEX idx_tasks_name ON tasks(name);
CREATE INDEX idx_tasks_node ON tasks(node_name);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_nodes_name ON nodes(name);
CREATE INDEX idx_nodes_active ON nodes(is_active);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
