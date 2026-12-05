CREATE TYPE comp14 AS (a int, b text); SELECT textout(t) FROM (SELECT ROW(12,'from subquery')::comp14::text AS t) s WHERE t IS NOT NULL;
