CREATE TYPE comp_m AS (x text); SELECT textout(t) FROM (SELECT ROW('inner')::comp_m::text AS t) s;
