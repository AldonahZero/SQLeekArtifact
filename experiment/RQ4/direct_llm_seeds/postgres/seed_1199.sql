CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(17, 'quote"double')::mycomp::text);
