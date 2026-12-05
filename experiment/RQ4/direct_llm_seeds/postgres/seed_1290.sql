CREATE TYPE comp AS (x int, y text); SELECT textout(textin((SELECT ROW(42, 'answer')::comp::text)));
