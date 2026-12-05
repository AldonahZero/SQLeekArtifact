CREATE TYPE comp14 AS (a int, b text); SELECT textout((SELECT (ROW(6, 'v')::comp14)::text)::textin) WHERE EXISTS (SELECT 1 FROM (SELECT 1) s);
