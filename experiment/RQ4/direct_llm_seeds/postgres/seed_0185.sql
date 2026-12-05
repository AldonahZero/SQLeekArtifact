CREATE TYPE u_t AS (u uuid); SELECT textout(ROW('00000000-0000-0000-0000-000000000000'::uuid)::u_t::text);
