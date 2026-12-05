CREATE TYPE special2 AS (s text); SELECT textout(textin(ROW(E'line\nbreak')::special2::text));
