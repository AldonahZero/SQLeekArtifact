CREATE TYPE comp8 AS (a text, b text, c text); SELECT textout(ROW('one','two','three')::comp8::text);
