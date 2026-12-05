CREATE TYPE comp12 AS (t text); SELECT textout(t) FROM (SELECT ROW('derived')::comp12::text AS t) d;
