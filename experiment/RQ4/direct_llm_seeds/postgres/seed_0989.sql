CREATE TYPE comp_nested AS (inner_comp text, n int); SELECT textout(ROW('inner', 7)::comp_nested::text);
