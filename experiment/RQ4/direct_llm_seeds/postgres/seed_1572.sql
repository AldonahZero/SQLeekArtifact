CREATE TYPE comp_empty AS (e text); SELECT textout(ROW('')::comp_empty::text);
