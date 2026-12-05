CREATE TYPE comp6 AS (a int, b text); SELECT textout(t) FROM (SELECT ROW(5,'w')::comp6::text AS t) sub;
