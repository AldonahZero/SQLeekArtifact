WITH t AS (SELECT 'cte value'::text AS v) SELECT textout(textin(v)) FROM t;
