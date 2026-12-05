CREATE TYPE comp AS (a int, b text); SELECT textout(t::text) FROM (SELECT ROW(3, 'three')::comp AS t) s;
