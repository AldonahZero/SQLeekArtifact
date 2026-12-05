CREATE TYPE comp AS (a int, b text); SELECT textout(c::text) FROM (SELECT ROW(1, 'nested')::comp AS c) sub;
