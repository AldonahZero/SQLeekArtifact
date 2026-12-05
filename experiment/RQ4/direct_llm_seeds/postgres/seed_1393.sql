CREATE TYPE t1 AS (a int); CREATE TYPE t2 AS (b t1, c text); SELECT (ROW((ROW(5))::t1, 'outer'))::t2::text;
