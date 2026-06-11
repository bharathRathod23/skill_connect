-- V9__users_role_nullable.sql
-- The onboarding contract allows OTP verification without a role
-- (role is selected later via PATCH /api/v1/users/{id}/role), so the
-- column must be nullable to match the application contract.

ALTER TABLE users ALTER COLUMN role DROP NOT NULL;
