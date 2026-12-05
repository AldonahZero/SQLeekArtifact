CREATE TYPE t12 AS (a text, b int); SELECT textout(ROW('two', 2)::t12::text);
