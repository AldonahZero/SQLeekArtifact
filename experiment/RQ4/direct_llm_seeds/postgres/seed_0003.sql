CREATE TYPE seed_comp AS (id int, label text, flag boolean); SELECT (ROW(42, 'nested', false)::seed_comp)::text;
