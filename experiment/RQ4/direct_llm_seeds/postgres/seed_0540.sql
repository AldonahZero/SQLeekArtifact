CREATE TYPE t6 AS (ts timestamp, t text); SELECT textout(textin(ROW(TIMESTAMP '2024-06-15 12:34:56', 'noon')::t6::text));
