-- V10__addresses.sql
-- Session addresses:
--  - listings.address: required (app-enforced) when location_type='seller_location'
--  - bookings.address: the resolved address where THIS session happens —
--    buyer-supplied for buyer_home, copied from the listing for
--    seller_location, empty for online.

ALTER TABLE listings ADD COLUMN address TEXT NOT NULL DEFAULT '';
ALTER TABLE bookings ADD COLUMN address TEXT NOT NULL DEFAULT '';
