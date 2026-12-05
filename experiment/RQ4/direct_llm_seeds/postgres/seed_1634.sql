CREATE TYPE comp4 AS (a int, b text); SELECT textout((SELECT ROW(3,'q')::comp4::text)::text);
