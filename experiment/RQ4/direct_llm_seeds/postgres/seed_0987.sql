CREATE TYPE comp_multi AS (a int, b text, c text); SELECT textout(ROW(1, 'two', 'three')::comp_multi::text);
