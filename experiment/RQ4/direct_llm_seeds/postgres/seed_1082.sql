CREATE TYPE comp_b AS (a text, b text); SELECT textout(ROW('left', 'right')::comp_b::text);
