WITH cte AS (SELECT ROW(7, 'cte')::record AS r) SELECT textout(r) FROM cte;
