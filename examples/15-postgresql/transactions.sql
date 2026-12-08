-- Only for your own educational PostgreSQL session. TEMP table lasts one session.
CREATE TEMP TABLE slots (id integer PRIMARY KEY, free integer NOT NULL CHECK (free >= 0));
INSERT INTO slots VALUES (42, 2);

BEGIN;
UPDATE slots SET free = free - 1 WHERE id = 42 AND free > 0;
COMMIT;

BEGIN;
UPDATE slots SET free = free - 1 WHERE id = 42 AND free > 0;
ROLLBACK;

SELECT free FROM slots WHERE id = 42; -- 1
