CREATE TYPE mycomp AS (a int, b text); SELECT textout(ARRAY[mycomp(1, 'a'), mycomp(2, 'b')]::text::text);
