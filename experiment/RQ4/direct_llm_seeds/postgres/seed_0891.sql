CREATE TYPE comp_k AS (u text); SELECT textout(ROW('unicode ' || chr(9731))::comp_k::text);
