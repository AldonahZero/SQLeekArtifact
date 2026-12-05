CREATE TYPE comp_unicode AS (s text); SELECT textout(ROW('snowman ' || chr(9731))::comp_unicode::text);
