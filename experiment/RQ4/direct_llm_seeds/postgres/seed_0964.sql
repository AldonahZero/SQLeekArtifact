CREATE TYPE comp8 AS (t text); SELECT textout(textin((SELECT ROW('subquery')::comp8::text)));
