CREATE TYPE pair AS (x int, y int); SELECT textout(ROW(1,2)::pair::text);
