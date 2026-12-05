CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(10, 'ten')::comp::text);
