CREATE TEMP TABLE roster (slot text NOT NULL, student text NOT NULL);
INSERT INTO roster SELECT 'Y' || n, 'demo' FROM generate_series(1,10000) AS n;
CREATE INDEX roster_slot_idx ON roster (slot);
ANALYZE roster;
EXPLAIN SELECT student FROM roster WHERE slot = 'Y42';
