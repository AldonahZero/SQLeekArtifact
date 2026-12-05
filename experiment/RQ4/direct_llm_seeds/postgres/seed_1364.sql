CREATE TYPE mycomp AS (a int, b text); SELECT textout((mycomp(1, 'a'), mycomp(2, 'b'))::text::text);
