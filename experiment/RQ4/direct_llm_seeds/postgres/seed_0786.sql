CREATE TYPE u_t AS (u uuid); SELECT textout(ROW('123e4567-e89b-12d3-a456-426614174000'::uuid)::u_t::text);
