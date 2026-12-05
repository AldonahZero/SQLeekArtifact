CREATE TYPE comp_d AS (id int, name text, note text); SELECT textout(ROW(7, 'seven', 'lucky')::comp_d::text);
