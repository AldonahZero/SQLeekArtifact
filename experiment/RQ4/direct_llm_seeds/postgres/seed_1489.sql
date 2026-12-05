CREATE TYPE empty_comp AS (); SELECT textout(textin(ROW()::empty_comp::text));
