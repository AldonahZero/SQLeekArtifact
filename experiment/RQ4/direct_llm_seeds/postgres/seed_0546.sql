CREATE TYPE t12 AS (s text); SELECT textout(textin((SELECT ROW('nested')::t12::text)));
