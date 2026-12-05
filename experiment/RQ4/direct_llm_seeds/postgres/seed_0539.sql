CREATE TYPE t5 AS (d date, t text); SELECT textout(textin(ROW(DATE '2024-01-01', 'new year')::t5::text));
