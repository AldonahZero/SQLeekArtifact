CREATE TYPE comp5 AS (a int, b text); SELECT (comp5(1, 'z'))::text UNION ALL SELECT (comp5(2, 'w'))::text;
