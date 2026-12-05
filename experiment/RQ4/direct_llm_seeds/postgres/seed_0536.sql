CREATE TYPE t2 AS (n numeric, s text); SELECT textout(textin(ROW(3.14, 'pi')::t2::text));
