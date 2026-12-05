CREATE TYPE t_t AS (t timestamp); SELECT textout(ROW('2020-01-01 00:00:00'::timestamp)::t_t::text);
