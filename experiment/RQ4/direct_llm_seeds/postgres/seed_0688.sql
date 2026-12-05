CREATE TYPE comp_g AS (a int, b int); SELECT textout(ROW(10,20)::comp_g::text);
