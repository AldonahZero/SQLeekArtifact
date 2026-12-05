CREATE TYPE pair AS (a int, b text); SELECT (ROW(1, 'join')::pair)::text FROM (VALUES (1)) AS t(x) JOIN (VALUES (1)) AS u(y) ON x = y;
