CREATE TYPE comp_c AS (n numeric, t text); SELECT textout(ROW(3.14, 'pi')::comp_c::text);
