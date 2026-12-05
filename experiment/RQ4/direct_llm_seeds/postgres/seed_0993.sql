CREATE TYPE comp_bool AS (b boolean); SELECT textout(ROW(true)::comp_bool::text);
