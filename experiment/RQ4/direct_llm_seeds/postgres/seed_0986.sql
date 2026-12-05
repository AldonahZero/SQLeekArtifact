CREATE TYPE comp_quote AS (s text); SELECT textout(ROW('it''s')::comp_quote::text);
