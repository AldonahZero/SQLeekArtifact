CREATE TYPE comp5 AS (s text); SELECT textout(ROW('with, comma')::comp5::text);
