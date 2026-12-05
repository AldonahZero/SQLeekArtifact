CREATE TYPE t11 AS (a int, b text); SELECT textout(ROW(1, 'one')::t11::text);
