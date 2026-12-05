CREATE TYPE comp_p AS (t text, c char(3)); SELECT textout(ROW('char', 'xy'::char(3))::comp_p::text);
