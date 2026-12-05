CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(15, 'fifteen')::comp::text);
