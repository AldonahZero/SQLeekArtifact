CREATE TYPE comp_g AS (v text); SELECT textout(ROW('quoted "value"')::comp_g::text);
