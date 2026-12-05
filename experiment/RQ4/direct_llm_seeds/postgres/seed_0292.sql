CREATE TYPE comp_l AS (t text); SELECT textout(ROW('comma, and (parens)')::comp_l::text);
