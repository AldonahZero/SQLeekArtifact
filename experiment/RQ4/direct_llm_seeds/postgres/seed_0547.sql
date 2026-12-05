CREATE TYPE t13 AS (s text); SELECT textout(textin(ROW('multi
line')::t13::text));
