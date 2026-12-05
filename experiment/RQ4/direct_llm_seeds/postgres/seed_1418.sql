CREATE TYPE comp7 AS (s text); SELECT textout(ROW('unicode ' || chr(9731))::comp7::text);
