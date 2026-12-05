CREATE TYPE t3 AS (s text, n int); SELECT textout(ROW('str', 99)::t3::text);
