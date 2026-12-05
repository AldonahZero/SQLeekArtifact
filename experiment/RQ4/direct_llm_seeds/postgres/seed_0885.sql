CREATE TYPE comp_e AS (v text); SELECT textout(ROW('nested')::comp_e::text);
