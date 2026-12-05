CREATE TYPE comp_j AS (ts timestamptz, t text); SELECT ROW('2024-06-01 12:00:00+00'::timestamptz, 'timestamp')::comp_j::text;
