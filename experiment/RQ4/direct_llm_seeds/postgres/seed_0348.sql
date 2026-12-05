CREATE TYPE t15 AS (a text); SELECT textout(ROW('quoted ''text''')::t15::text);
