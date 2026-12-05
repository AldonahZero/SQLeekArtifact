CREATE TYPE pair AS (x int, y int); SELECT textout(textin(ROW(10, 20)::pair::text));
