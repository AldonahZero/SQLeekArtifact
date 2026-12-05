CREATE TYPE empty_type AS (); SELECT textout(ROW()::empty_type::text::text);
