CREATE TYPE mycomp AS (a int, b text); SELECT textout((ROW(1, 'x')::mycomp)::text) FROM (VALUES (1)) v(x);
