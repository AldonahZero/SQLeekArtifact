CREATE TYPE comp_j AS (a int, b int); SELECT textout(ROW(1, 2)::comp_j::text);
