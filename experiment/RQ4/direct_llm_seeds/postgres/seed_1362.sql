CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT (mycomp(1, 'sub'))::text)::text);
