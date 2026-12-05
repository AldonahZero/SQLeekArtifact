CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(4, 'quote''s')::mycomp::text);
