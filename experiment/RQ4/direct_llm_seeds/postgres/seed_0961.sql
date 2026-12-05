CREATE TYPE comp5 AS (a text, b text, c text); SELECT textout(textin(ROW('one', 'two', 'three')::comp5::text));
