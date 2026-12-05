CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'unicode é 你好')::comp::text);
