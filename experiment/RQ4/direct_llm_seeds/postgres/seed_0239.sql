CREATE TYPE comp4 AS (a int, b int, c text); SELECT textout(ROW(1, 2, 'three')::comp4::text);
