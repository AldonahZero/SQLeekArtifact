CREATE TYPE comp_q AS (a text, b text); SELECT textout(ROW('x', 'y')::comp_q::text) UNION ALL SELECT textout(ROW('z', 'w')::comp_q::text);
