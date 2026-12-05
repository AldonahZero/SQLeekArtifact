CREATE TYPE comp7 AS (a int, b text); SELECT (comp7(1, 'b'))::text EXCEPT SELECT (comp7(2, 'c'))::text;
