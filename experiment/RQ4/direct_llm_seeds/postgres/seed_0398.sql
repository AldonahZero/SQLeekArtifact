CREATE TYPE comp13 AS (a int, b text); SELECT textout(ROW(13, 'thirteen')::comp13::text) FROM (SELECT 1 AS x) AS s WHERE x = 1;
