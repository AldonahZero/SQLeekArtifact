CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(12, 'o')::mycomp)::text);
