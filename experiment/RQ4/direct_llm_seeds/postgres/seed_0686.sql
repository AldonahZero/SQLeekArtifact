CREATE TYPE comp_e AS (nested comp_a, label text); SELECT textout(ROW(ROW(1,'x')::comp_a, 'outer')::comp_e::text);
