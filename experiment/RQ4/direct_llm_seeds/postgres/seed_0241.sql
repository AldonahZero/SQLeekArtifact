CREATE TYPE comp6 AS (a text, b text, c text); SELECT textout(ROW('a', 'b', 'c')::comp6::text);
