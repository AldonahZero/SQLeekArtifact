CREATE TYPE comp8 AS (s text); SELECT textout(ROW('with {braces}')::comp8::text);
