CREATE TYPE comp_d AS (d date, t text); SELECT ROW('2024-01-01'::date, 'new year')::comp_d::text;
