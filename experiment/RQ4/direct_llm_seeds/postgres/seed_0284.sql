CREATE TYPE comp_d AS (id int, name text, active boolean); SELECT textout(ROW(42, 'answer', true)::comp_d::text);
