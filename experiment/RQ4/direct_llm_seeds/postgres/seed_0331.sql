CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(1, 'nested')::mycomp::text);
