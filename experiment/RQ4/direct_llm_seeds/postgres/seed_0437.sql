CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(2, 'two')::comp::text);
