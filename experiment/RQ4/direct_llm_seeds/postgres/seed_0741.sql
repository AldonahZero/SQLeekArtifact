CREATE TYPE comp11 AS (a text, b text); SELECT textout(ROW('multi', E'line\nbreak')::comp11::text);
