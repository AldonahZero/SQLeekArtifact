CREATE TYPE comp2 AS (n numeric, s text); SELECT textout((SELECT ROW(3.14, 'pi')::comp2)::text::text);
