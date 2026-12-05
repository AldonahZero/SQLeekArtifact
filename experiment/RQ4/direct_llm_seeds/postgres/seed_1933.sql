CREATE TYPE nested AS (id int, info text); SELECT (nested(42, 'info'))::text;
