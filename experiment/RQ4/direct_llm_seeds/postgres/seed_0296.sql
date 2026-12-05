CREATE TYPE comp_p AS (t text); SELECT textout(ROW('unicode éèê')::comp_p::text);
