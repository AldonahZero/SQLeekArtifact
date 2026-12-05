CREATE TYPE triple AS (a int, b int, c text); SELECT textout(ROW(1, 2, 'three')::triple::text);
