CREATE TYPE comp13 AS (a int, b text); SELECT textout(t::textin) FROM (SELECT (ROW(4, 'w')::comp13)::text AS t UNION ALL SELECT 'plain') u;
