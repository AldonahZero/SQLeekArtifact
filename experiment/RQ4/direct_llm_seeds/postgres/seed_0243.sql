CREATE TYPE comp8 AS (t text, n int); SELECT textout(ROW('text', 99)::comp8::text);
