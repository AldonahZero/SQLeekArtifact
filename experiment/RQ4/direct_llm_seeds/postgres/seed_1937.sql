CREATE TYPE comp2 AS (a int, b text); SELECT (SELECT (comp2(1, 'sub'))::text);
