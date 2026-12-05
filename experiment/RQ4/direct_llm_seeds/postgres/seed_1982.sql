CREATE TYPE ts_type AS (ts timestamp); SELECT (ROW('2023-01-01 12:00:00'::timestamp)::ts_type)::text;
