CREATE TYPE t1 AS (a int); CREATE TYPE t2 AS (b t1); SELECT textout(ROW(ROW(5)::t1)::t2::text);
