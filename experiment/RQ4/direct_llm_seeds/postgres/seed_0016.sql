CREATE TYPE seed_comp AS (p point, q text); SELECT (ROW(point(1,2), 'pt')::seed_comp)::text;
