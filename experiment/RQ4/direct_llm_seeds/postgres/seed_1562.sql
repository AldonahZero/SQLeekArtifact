CREATE TYPE comp_quotes AS (s text); SELECT textout(ROW('he said "hi"')::comp_quotes::text);
