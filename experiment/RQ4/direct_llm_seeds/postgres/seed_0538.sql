CREATE TYPE t4 AS (b boolean, t text); SELECT textout(textin(ROW(true, 'yes')::t4::text));
