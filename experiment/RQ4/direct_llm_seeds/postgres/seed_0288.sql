CREATE TYPE comp_h AS (v text); SELECT textout(ROW(E'new\nline')::comp_h::text);
