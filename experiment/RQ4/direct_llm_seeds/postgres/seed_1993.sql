CREATE TYPE pair AS (a int, b text); SELECT (ROW(1, 'nested')::pair)::text FROM (SELECT 1) AS sub;
