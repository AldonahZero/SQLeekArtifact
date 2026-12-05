CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(9, 'nine')::comp::text);
