CREATE TYPE comp_j AS (p text, q text); SELECT textout(ROW('line1' || chr(10) || 'line2', 'end')::comp_j::text);
