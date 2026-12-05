CREATE TYPE comp9 AS (s text); SELECT textout(ROW('with \ backslash')::comp9::text);
