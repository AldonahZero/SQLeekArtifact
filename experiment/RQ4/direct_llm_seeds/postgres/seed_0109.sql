CREATE TYPE comp4 AS (val numeric, ts timestamptz); SELECT (ROW(3.14, '2024-01-02 03:04:05+00')::comp4)::text;
