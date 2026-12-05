CREATE TYPE empty_comp AS (); SELECT textout(ROW()::empty_comp::text);
