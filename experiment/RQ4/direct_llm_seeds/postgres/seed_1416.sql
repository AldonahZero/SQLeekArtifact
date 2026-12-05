CREATE TYPE comp5 AS (s text); SELECT textout(ROW('with ''quote''')::comp5::text);
