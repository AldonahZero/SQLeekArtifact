CREATE TYPE t1 AS (x int, y text); SELECT (t1(1, 'one'))::text, (t1(2, 'two'))::text;
