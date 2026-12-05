CREATE TYPE comp_n AS (t text, m money); SELECT textout(ROW('money', 12.34::money)::comp_n::text);
