CREATE TYPE comp_multi AS (a int, b text, c numeric); SELECT textout(ROW(1, 'two', 3.14)::comp_multi::text);
