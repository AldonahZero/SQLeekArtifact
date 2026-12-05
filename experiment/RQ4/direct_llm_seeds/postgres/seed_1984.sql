CREATE TYPE bytea_type AS (data bytea); SELECT (ROW('\xDEADBEEF'::bytea)::bytea_type)::text;
