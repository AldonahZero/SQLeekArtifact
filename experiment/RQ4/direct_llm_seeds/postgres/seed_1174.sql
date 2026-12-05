CREATE TYPE mycomp AS (a int, b text); WITH cte AS (SELECT ROW(4,'cte')::mycomp AS c) SELECT textout(textin(c::text)) FROM cte;
