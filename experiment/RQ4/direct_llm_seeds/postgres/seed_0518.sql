CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(8, 's')::mycomp)::text);
