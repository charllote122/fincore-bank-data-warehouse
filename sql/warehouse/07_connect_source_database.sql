
-- 1. Enable PostgreSQL Foreign Data Wrapper
CREATE EXTENSION IF NOT EXISTS postgres_fdw;

-- 2. Create a schema for source database tables
CREATE SCHEMA IF NOT EXISTS source;

-- 3. Register the source database connection
CREATE SERVER fincore_source_server
FOREIGN DATA WRAPPER postgres_fdw
OPTIONS (
    host 'localhost',
    port '5432',
    dbname 'fincore_bank'
);

-- 4. Map the local PostgreSQL user to the source user
CREATE USER MAPPING FOR postgres
SERVER fincore_source_server
OPTIONS (
    user 'postgres',
    password 'postgres'
);
