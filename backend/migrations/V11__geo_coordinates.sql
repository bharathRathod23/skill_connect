-- V11__geo_coordinates.sql
-- Optional exact coordinates alongside free-text addresses. Free-text
-- geocoding is fuzzy (maps may resolve the wrong building); when present,
-- navigation links target the exact pin instead.

ALTER TABLE listings ADD COLUMN latitude DOUBLE PRECISION, ADD COLUMN longitude DOUBLE PRECISION;
ALTER TABLE bookings ADD COLUMN latitude DOUBLE PRECISION, ADD COLUMN longitude DOUBLE PRECISION;
