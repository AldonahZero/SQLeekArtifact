CREATE TYPE comp2 AS (x text, y text); SELECT textout(ROW('alpha', 'beta')::comp2::text);
