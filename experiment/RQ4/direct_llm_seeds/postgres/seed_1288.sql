CREATE TYPE special AS (s text); SELECT textout(textin(ROW('a,b"c''d')::special::text));
