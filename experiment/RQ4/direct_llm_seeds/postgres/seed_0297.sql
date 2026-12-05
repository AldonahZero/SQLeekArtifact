CREATE TYPE comp_q AS (t text); SELECT textout(ROW('emoji 😀')::comp_q::text);
