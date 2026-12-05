CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(12, 'twelve')::comp::text);
