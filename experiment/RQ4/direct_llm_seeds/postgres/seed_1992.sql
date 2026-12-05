CREATE TYPE pair AS (a int, b text); WITH cte AS (SELECT ROW(1, 'cte')::pair AS p) SELECT p::text FROM cte;
