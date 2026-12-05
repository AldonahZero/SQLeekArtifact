CREATE TYPE comp6 AS (s text); SELECT textout(ROW('with "quotes"')::comp6::text);
