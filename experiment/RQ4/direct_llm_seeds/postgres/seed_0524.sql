CREATE TYPE mycomp AS (a int, b text); SELECT textout((SELECT ROW(14, 'm')::mycomp)::text);
