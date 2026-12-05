CREATE TYPE t16 AS (s text); SELECT textout(textin(ROW('unicode é你')::t16::text));
