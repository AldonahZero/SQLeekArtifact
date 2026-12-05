CREATE TYPE comp_sub AS (s int); SELECT textout((SELECT ROW(5)::comp_sub)::text);
