CREATE TYPE comp_j AS (b boolean, t text); SELECT textout(ROW(true, 'flag')::comp_j::text);
