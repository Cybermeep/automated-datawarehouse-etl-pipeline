-- Initialize PostgreSQL database
CREATE DATABASE IF NOT EXISTS data_warehouse;

-- Create roles and permissions
CREATE ROLE etl_user WITH LOGIN PASSWORD 'etl_password';
GRANT CONNECT ON DATABASE data_warehouse TO etl_user;

-- Create schema
CREATE SCHEMA IF NOT EXISTS warehouse;
GRANT USAGE ON SCHEMA warehouse TO etl_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA warehouse TO etl_user;