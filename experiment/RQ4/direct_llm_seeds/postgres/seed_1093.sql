CREATE TYPE comp_m AS (t text); SELECT textout(ROW(t)::comp_m::text) FROM (SELECT 'from_cte'::text AS t) AS cte;
