CREATE TYPE t2 AS (a int, b int); SELECT textout(ROW(1, 2)::t2::text);
