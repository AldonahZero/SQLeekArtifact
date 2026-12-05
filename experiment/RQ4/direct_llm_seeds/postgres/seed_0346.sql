CREATE TYPE t13 AS (a text, b text, c text); SELECT textout(ROW('a', 'b', 'c')::t13::text);
