# syntax=docker/dockerfile:1.4
# PostgreSQL 18.3 ASan + LLVM coverage image for reproducing BUG #194xx.
FROM griffin_base AS postgres_src
ARG PG_TAG=REL_18_3
RUN git clone --depth 1 --branch "${PG_TAG}" https://github.com/postgres/postgres.git /root/postgres

FROM griffin_base AS postgres_asan_build
ARG MAKE_JOBS=16
COPY --from=postgres_src /root/postgres /root/postgres
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends       bison flex libz-dev     && rm -rf /var/lib/apt/lists/*
WORKDIR /root/bld_asan_cov
RUN CC=clang-12 CXX=clang++-12     CFLAGS="-O1 -g -fsanitize=address -fno-omit-frame-pointer -fprofile-instr-generate -fcoverage-mapping"     CXXFLAGS="-O1 -g -fsanitize=address -fno-omit-frame-pointer -fprofile-instr-generate -fcoverage-mapping"     LDFLAGS="-fsanitize=address -fprofile-instr-generate -fcoverage-mapping"     /root/postgres/configure --prefix=/usr/local/pgsql --enable-debug --enable-cassert --without-readline --without-icu
RUN make -j"${MAKE_JOBS}"
RUN make install DESTDIR=/root/pg_install -j"${MAKE_JOBS}"

FROM griffin_base AS sqleek_postgres_18_3_asan_llvmcov
COPY --from=postgres_asan_build /root/pg_install/usr/local/pgsql /usr/local/pgsql
RUN groupadd --system postgres &&     useradd --system --gid postgres --home-dir /home/postgres postgres &&     mkdir -p /home/postgres /var/lib/postgresql &&     chown -R postgres:postgres /home/postgres /var/lib/postgresql
ENV PG_BIN=/usr/local/pgsql/bin/postgres     PG_CTL=/usr/local/pgsql/bin/pg_ctl     INITDB=/usr/local/pgsql/bin/initdb     PSQL=/usr/local/pgsql/bin/psql     LLVM_PROFDATA_BIN=llvm-profdata-12     LLVM_COV_BIN=llvm-cov-12     ASAN_OPTIONS=abort_on_error=1:detect_leaks=0     ASAN_SYMBOLIZER_PATH=/usr/lib/llvm-12/bin/llvm-symbolizer