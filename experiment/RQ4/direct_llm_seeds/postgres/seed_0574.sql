CREATE TYPE outer_t AS (inner_t text, num int); SELECT textout(ROW('inner', 5)::outer_t::text::text);
