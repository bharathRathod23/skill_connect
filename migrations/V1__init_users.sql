-- V1__init_users.sql
-- Forward migration: create user_role enum, auth_method enum, and users table.

CREATE TYPE user_role AS ENUM ('seller', 'buyer');

CREATE TYPE auth_method AS ENUM ('mobile_otp', 'google_sso', 'apple_sso');

CREATE TABLE users (
    id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    mobile_e164 VARCHAR(20) UNIQUE,
    email       VARCHAR(255),
    role        user_role   NOT NULL,
    auth_method auth_method NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
