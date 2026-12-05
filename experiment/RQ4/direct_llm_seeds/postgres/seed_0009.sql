CREATE TYPE seed_comp AS (n numeric, s text); SELECT (ROW(3.14, 'pi')::seed_comp)::text;
