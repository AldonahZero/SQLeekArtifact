CREATE TYPE t14 AS (a int, b int, c int); SELECT textout(ROW(1, 2, 3)::t14::text);
