CREATE TYPE comp8 AS (a text, b text); SELECT textout(ROW('x', 'y')::comp8::text) WHERE EXISTS (SELECT 1);
