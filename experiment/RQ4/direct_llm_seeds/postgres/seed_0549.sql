CREATE TYPE t15 AS (s text); SELECT textout(textin(ROW('quote''s')::t15::text));
