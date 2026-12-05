CREATE TYPE comp3 AS (nested comp2, note text); SELECT (ROW(ROW(7, 'inner', ARRAY['a'])::comp2, 'outer')::comp3)::text;
