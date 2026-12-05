CREATE TYPE t6 AS (u text); SELECT textout(ROW('unicode ' || chr(9731))::t6::text);
