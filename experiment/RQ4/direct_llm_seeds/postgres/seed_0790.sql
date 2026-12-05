CREATE TYPE e_t AS (e text); SELECT textout(ROW('line1' || chr(10) || 'line2')::e_t::text);
