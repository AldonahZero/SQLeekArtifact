CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin(ROW(5,'nested')::mycomp::text)) WHERE EXISTS (SELECT 1 FROM (SELECT ROW(6,'x')::mycomp) s);
