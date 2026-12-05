CREATE TYPE mycomp AS (a int, b text, c boolean); SELECT textout(textin(ROW(1,'hello',true)::mycomp::text));
