CREATE TYPE c_t AS (c text); SELECT textout(ROW(('comma, semi; colon:'))::c_t::text);
