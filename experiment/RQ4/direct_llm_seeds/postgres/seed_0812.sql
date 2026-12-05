CREATE TYPE nested_type AS (x int, y text); CREATE TYPE outer_type AS (id int, inner_val nested_type); SELECT textout(ROW(1, ROW(2, 'nested')::nested_type)::outer_type::text);
