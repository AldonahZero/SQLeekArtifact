CREATE TYPE mycomp AS (a int, b text); SELECT textout(textin((SELECT ROW(42,'nested')::mycomp)::text));
