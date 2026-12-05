CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin((SELECT c::text FROM (SELECT ROW(2,'inner')::mycomp AS c) s));
