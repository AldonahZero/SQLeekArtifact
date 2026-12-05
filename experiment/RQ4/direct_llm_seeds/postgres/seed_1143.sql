CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(13, 'n')::my_comp::text) FROM (VALUES (1)) v(x);
