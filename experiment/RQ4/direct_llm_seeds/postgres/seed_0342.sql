CREATE TYPE t9 AS (a text, b text); SELECT textout(ROW('x', NULL)::t9::text);
