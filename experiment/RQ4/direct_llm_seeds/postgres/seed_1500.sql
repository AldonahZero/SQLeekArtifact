WITH cte AS (SELECT ROW(3, 'cte')::mycomp AS c) SELECT textout(textin(c::text)) FROM cte;
