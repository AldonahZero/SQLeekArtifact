CREATE TYPE mycomp AS (a int, b text); SELECT (SELECT (mycomp(1, 'nested'))::text);
