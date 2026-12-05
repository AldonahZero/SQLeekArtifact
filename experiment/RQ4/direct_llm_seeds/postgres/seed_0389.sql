CREATE TYPE comp4 AS (a int, b int); SELECT textout(ROW(1, 2)::comp4::text);
