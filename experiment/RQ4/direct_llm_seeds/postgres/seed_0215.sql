CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(ROW(1, 'nested')::comp, 'outer')::comp::text);
