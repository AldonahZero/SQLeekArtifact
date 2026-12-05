CREATE TYPE comp14 AS (a int, b int); SELECT textout(ROW(1,2)::comp14::text) UNION ALL SELECT textout(ROW(3,4)::comp14::text);
