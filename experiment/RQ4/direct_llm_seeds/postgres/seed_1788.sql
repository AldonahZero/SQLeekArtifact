CREATE TYPE comp8 AS (a int, b text, c bool); SELECT textout(textin(ROW(1,'x',true)::comp8::text));
