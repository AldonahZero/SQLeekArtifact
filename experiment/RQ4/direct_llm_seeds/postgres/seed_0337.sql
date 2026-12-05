CREATE TYPE t4 AS (p text, q text); SELECT textout(ROW('foo', 'bar')::t4::text);
