CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(11, 'eleven')::comp::text);
