CREATE TYPE t1 AS (a int, b text); CREATE TYPE t2 AS (p t1, q text); SELECT textout(ROW(ROW(1, 'inner')::t1, 'outer')::t2::text::text);
