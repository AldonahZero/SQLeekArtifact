CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(13, 'paren)')::mycomp::text);
