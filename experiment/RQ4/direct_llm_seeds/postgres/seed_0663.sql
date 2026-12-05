CREATE TYPE comp_m AS (p point, t text); SELECT ROW('(1,2)'::point, 'point')::comp_m::text;
