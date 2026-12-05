CREATE TYPE comp13 AS (a int, b text); WITH t AS (SELECT ROW(3,'cte')::comp13 AS c) SELECT textout(textin(c::text)) FROM t;
