CREATE TYPE comp3 AS (n numeric, t text); SELECT textout(textin(ROW(3.14, 'pi')::comp3::text));
