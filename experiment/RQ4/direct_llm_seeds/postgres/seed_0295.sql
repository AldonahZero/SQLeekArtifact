CREATE TYPE comp_o AS (t text); SELECT textout(ROW('tab\there')::comp_o::text);
