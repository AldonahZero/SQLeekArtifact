CREATE TYPE comp6 AS (d date, t text); SELECT textout(textin(ROW('2024-01-01'::date, 'new year')::comp6::text));
