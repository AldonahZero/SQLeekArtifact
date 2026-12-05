CREATE TYPE comp_num AS (n numeric); SELECT textout(ROW(3.14159)::comp_num::text);
