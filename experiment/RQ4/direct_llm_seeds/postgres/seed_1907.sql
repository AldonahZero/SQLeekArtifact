CREATE TYPE pair AS (x int, y int); SELECT textout(ROW(3, 4)::pair::text);
