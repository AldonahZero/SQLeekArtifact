CREATE TYPE seed_comp AS (id int, label text); SELECT (ROW(1, 'a')::seed_comp)::text, (ROW(2, 'b')::seed_comp)::text;
