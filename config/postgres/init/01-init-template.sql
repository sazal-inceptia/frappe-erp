-- ====================================================================
-- 01-init-template.sql
-- ====================================================================
-- Resolves PostgreSQL 15+ "permission denied for schema public" error.
-- PostgreSQL 15 revoked the default CREATE permission on the 'public' schema.
-- When Frappe's setup_database() runs "CREATE DATABASE <site_db>", PostgreSQL
-- clones 'template1'. By configuring template1 here, every new database
-- created by Frappe automatically inherits full permissions on 'public'.
-- ====================================================================

\c template1

-- Grant full schema permissions to PUBLIC on template1
GRANT ALL ON SCHEMA public TO PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO PUBLIC;

-- Default privileges for future objects created in the public schema
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON FUNCTIONS TO PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TYPES TO PUBLIC;

\echo 'template1 initialized with public schema permissions for Frappe sites.'

