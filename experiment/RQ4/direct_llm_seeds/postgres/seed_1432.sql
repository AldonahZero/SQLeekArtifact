CREATE TYPE comp AS (a int, b text); SELECT textout(text (ROW(42, 'hello')::comp)::text);
