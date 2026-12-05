CREATE TYPE t10 AS (s text); SELECT textout(textin((SELECT ROW('subquery')::t10::text)));
