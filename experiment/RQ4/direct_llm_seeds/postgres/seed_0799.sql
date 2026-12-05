CREATE TYPE enum_t AS (e mood); CREATE TYPE mood AS ENUM ('sad','ok','happy'); SELECT textout(ROW('happy'::mood)::enum_t::text);
