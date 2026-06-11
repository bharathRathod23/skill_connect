-- U1__init_users.sql
-- Reverse (undo) migration: drop users table and enum types introduced by V1.

DROP TABLE IF EXISTS users;
DROP TYPE  IF EXISTS auth_method;
DROP TYPE  IF EXISTS user_role;
