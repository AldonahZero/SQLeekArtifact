CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'paren)inside')::comp::text);
