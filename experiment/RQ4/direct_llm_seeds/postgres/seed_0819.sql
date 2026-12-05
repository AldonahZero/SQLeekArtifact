CREATE TYPE comp5 AS (a int, b text); SELECT textout((SELECT c::text FROM (SELECT ROW(1, 'nested subquery')::comp5 AS c) s)::text);
