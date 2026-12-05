CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(4, 'four')::comp::text);
