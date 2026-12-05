CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, repeat('z', 500))::comp::text);
