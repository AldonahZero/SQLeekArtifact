CREATE TYPE t14 AS (s text); SELECT textout(textin(ROW('tab	here')::t14::text));
