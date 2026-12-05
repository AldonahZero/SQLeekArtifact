CREATE TYPE t16 AS (a text); SELECT textout(ROW('backslash \ text')::t16::text);
