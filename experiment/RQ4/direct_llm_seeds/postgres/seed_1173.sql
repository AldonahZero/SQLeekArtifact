CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin(ROW(3,'outer')::mycomp::text)) FROM (SELECT 1) t;
