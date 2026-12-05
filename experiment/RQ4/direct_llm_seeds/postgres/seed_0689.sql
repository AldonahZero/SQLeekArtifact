CREATE TYPE comp_h AS (s text, d date); SELECT textout(ROW('today', DATE '2024-01-01')::comp_h::text);
