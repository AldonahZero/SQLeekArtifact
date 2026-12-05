CREATE TYPE t10 AS (a text, b text); SELECT textout(ROW(NULL, 'y')::t10::text);
