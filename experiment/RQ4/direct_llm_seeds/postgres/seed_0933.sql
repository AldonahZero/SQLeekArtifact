CREATE TYPE comp3 AS (id int, nested comp1); SELECT (ROW(1, ROW(2, 'inner')::comp1)::comp3)::text;
