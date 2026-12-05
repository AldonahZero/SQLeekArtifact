CREATE TYPE arrcomp AS (nums int[], tags text[]); SELECT textout(textin(ROW(ARRAY[1,2,3], ARRAY['a','b'])::arrcomp::text));
