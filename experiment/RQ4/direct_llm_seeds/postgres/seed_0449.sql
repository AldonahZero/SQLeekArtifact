CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(14, 'fourteen')::comp::text);
