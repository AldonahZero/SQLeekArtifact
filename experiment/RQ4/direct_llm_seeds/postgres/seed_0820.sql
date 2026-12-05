CREATE TYPE comp6 AS (a int, b text); WITH cte AS (SELECT ROW(1, 'cte')::comp6 AS c) SELECT textout(c::text) FROM cte;
