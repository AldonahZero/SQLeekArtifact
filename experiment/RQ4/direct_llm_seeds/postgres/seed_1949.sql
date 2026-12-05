CREATE TYPE comp14 AS (a int, b text); SELECT (comp14(1, 'j'))::text HAVING true;
