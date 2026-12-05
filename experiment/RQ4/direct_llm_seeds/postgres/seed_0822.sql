CREATE TYPE comp8 AS (a int, b text); SELECT textout(c::text) FROM (VALUES (ROW(1, 'values')::comp8), (ROW(2, 'values2')::comp8)) AS v(c);
