CREATE TYPE comp4 AS (a int, b int); SELECT textout(ROW(10, 20)::comp4::text);
