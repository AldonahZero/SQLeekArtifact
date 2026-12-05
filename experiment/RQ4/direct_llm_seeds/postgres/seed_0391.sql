CREATE TYPE comp6 AS (a text, b comp5); SELECT textout(ROW('outer', ROW('inner')::comp5)::comp6::text);
