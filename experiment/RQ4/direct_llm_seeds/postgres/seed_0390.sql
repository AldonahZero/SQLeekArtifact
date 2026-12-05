CREATE TYPE comp5 AS (t text); SELECT textout(ROW('nested')::comp5::text);
