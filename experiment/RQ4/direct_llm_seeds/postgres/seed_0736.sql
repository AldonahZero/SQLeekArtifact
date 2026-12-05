CREATE TYPE comp6 AS (a int, b int); SELECT textout(ROW(1,2)::comp6::text) FROM (SELECT 1) AS sub;
