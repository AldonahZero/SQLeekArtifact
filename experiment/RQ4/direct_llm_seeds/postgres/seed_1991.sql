CREATE TYPE pair AS (a int, b text); SELECT (SELECT (ROW(1, 'subquery')::pair)::text) AS result;
