CREATE TYPE comp_t AS (t text); SELECT textout(ROW('percent % sign')::comp_t::text);
