CREATE TYPE pair AS (a int, b text); SELECT (ROW(1, 'lateral')::pair)::text FROM (SELECT 1) AS t, LATERAL (SELECT ROW(1, 'lateral')::pair) AS l(p);
