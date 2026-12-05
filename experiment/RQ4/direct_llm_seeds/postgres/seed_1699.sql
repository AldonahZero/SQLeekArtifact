CREATE TYPE comp AS (a int, b text); WITH cte AS (SELECT ROW(12, 'twelve')::comp AS c) SELECT textout(c::text) FROM cte;
