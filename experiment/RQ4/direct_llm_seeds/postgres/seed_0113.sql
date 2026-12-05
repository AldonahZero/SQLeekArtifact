CREATE TYPE comp8 AS (a int, b text); SELECT textout(t::textin) FROM (SELECT (ROW(5, 'nested')::comp8)::text AS t) s;
