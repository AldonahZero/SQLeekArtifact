CREATE TYPE comp7 AS (s text); SELECT textout(ROW('with (parens)')::comp7::text);
