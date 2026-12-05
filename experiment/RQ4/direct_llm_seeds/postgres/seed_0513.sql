CREATE TYPE mycomp AS (a int, b text); SELECT textout(t::text) FROM (VALUES (ROW(3, 'z')::mycomp)) AS v(t);
