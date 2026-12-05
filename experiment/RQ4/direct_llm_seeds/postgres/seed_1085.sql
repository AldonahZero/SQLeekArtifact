CREATE TYPE comp_e AS (s text); SELECT textout(ROW('nested (parens) and, commas')::comp_e::text);
