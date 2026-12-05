CREATE TYPE comp_unicode AS (u text); SELECT textout(ROW('café ☃')::comp_unicode::text);
