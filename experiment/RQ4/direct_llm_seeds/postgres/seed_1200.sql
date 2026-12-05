CREATE TYPE mycomp AS (a int, b text); SELECT textout(ROW(18, 'space  space')::mycomp::text);
