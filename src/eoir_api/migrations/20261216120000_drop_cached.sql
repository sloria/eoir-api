-- name: migrate-20261216120000-up
-- Cache hits never counted toward quota
DELETE FROM lookups WHERE cached = 1;
ALTER TABLE lookups DROP COLUMN cached;

-- name: migrate-20261216120000-down
ALTER TABLE lookups ADD COLUMN cached INTEGER NOT NULL DEFAULT 0;
