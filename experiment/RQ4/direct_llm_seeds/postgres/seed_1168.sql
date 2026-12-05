CREATE TYPE mycomp AS (x text, y text); SELECT textout(textin(ROW('foo','bar')::mycomp::text));
