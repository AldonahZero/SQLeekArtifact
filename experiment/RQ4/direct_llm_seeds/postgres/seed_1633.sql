CREATE TYPE comp3 AS (nested comp1, val text); SELECT textout(ROW(ROW(2,'y')::comp1, 'z')::comp3::text::text);
