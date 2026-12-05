CREATE TYPE comp8 AS (a int, b text); SELECT textout(ROW(NULL, 'only')::comp8::text::text);
