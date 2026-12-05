CREATE TYPE t9 AS (a int, b int); SELECT textout(textin(ROW(1,2)::t9::text));
