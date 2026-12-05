CREATE TYPE comp9 AS (t text); SELECT textout(ROW('nested query')::comp9::text) FROM (SELECT 1) s;
