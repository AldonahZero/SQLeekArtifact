CREATE TYPE comp_esc AS (e text); SELECT textout(ROW(E'tab\there')::comp_esc::text);
