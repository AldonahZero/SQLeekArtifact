CREATE TYPE comp_t AS (n int, s text); SELECT ROW(1, 'one')::comp_t::text || ' suffix';
