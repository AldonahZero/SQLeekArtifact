CREATE TYPE comp13 AS (v text); SELECT (ROW(repeat('z', 100))::comp13)::text;
