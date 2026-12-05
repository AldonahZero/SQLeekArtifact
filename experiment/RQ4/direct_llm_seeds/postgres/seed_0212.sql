CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'back\slash')::comp::text);
