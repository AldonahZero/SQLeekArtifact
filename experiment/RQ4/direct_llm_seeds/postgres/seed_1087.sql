CREATE TYPE comp_g AS (v text); SELECT textout(t) FROM (SELECT ROW('inner')::comp_g::text AS t) AS q;
