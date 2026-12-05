WITH cte AS (SELECT ROW(5, 'cte value', true)::record::text AS r) SELECT textout(r::text) FROM cte;
