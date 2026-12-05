CREATE TYPE comp13 AS (t text); WITH cte AS (SELECT ROW('cte')::comp13::text AS t) SELECT textout(t) FROM cte;
