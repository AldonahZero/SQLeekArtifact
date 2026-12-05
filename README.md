# SQLeek

SQLeek is a risk-guided DBMS fuzzing framework. It identifies SQL-reachable
risk regions from historical bug fixes and testing information, analyzes their
execution contexts to synthesize executable stateful SQL seeds, and incorporates
risk information into runtime fuzzing guidance to prioritize the exploration of
risk regions.

The current implementation supports MySQL, PostgreSQL, MariaDB, and MonetDB.

![SQLeek overview](media/overview.png)

## BUGList

To preserve double-blind review, we will publish the full report links after acceptance.

| DBMS | Bug ID | Status | Component | Bug Type | Report Link |
|---|---|---|---|---|---|
| PostgreSQL | #194xx | Fixed | executor | SEGV | [https://www.postgresql.org/message-id/194xx](https://www.postgresql.org/message-id/194xx) |
| PostgreSQL | #194xx | Fixed | optimizer/plan | AF | [https://www.postgresql.org/message-id/194xx](https://www.postgresql.org/message-id/194xx) |
| PostgreSQL | #195xx | Confirmed | pl/plpgsql | SEGV | [https://www.postgresql.org/message-id/195xx](https://www.postgresql.org/message-id/195xx) |
| MySQL | CVE-2026-10xx31 | Confirmed | Query Optimizer | NPD | [https://www.cve.org/CVERecord?id=CVE-2026-10xx31](https://www.cve.org/CVERecord?id=CVE-2026-10xx31) |
| MySQL | CVE-2026-10xx32 | Fixed | sql_union | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-10xx32](https://www.cve.org/CVERecord?id=CVE-2026-10xx32) |
| MySQL | CVE-2026-10xx20 | Fixed | decimal | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-10xx20](https://www.cve.org/CVERecord?id=CVE-2026-10xx20) |
| MySQL | CVE-2026-10xx30 | Fixed | Query Optimizer | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-10xx30](https://www.cve.org/CVERecord?id=CVE-2026-10xx30) |
| MySQL | S32775xx | Confirmed | sql_union | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | CVE-2026-6xx93 | Confirmed | sql_string | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-6xx93](https://www.cve.org/CVERecord?id=CVE-2026-6xx93) |
| MySQL | CVE-2026-10xx56 | Fixed | item_geofunc | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-10xx56](https://www.cve.org/CVERecord?id=CVE-2026-10xx56) |
| MySQL | CVE-2026-6xx11 | Fixed | item_timefunc | SEGV | [https://www.cve.org/CVERecord?id=CVE-2026-6xx11](https://www.cve.org/CVERecord?id=CVE-2026-6xx11) |
| MySQL | S30198xx | Fixed | decimal | SEGV | [https://bugs.mysql.com/bug.php?id=S30198xx](https://bugs.mysql.com/bug.php?id=S30198xx) |
| MySQL | S32775xx | Confirmed | Query Optimizer | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Confirmed | Query Optimizer | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Confirmed | item_timefunc | SEGV | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | DDL/Field_time | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | DDL/Field_time | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | JSON Duality View | SEGV | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | JSON Duality View | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | JSON Duality View | NPD | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | JSON Duality View | HBOF | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | sp | HBOF | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | MySQL Client | OOBR | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MySQL | S32775xx | Fixed | MySQL Client | OOBR | [https://bugs.mysql.com/bug.php?id=S32775xx](https://bugs.mysql.com/bug.php?id=S32775xx) |
| MariaDB | MDEV-399xx | Confirmed | Optimizer - Window functions | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Reported | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Confirmed | Optimizer | NPD | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Fixed | GIS | NPD | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Confirmed | Optimizer - CTE | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Fixed | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-399xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-399xx](https://jira.mariadb.org/browse/MDEV-399xx) |
| MariaDB | MDEV-398xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Reported | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Reported | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Reported | Server | BOF | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Reported | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Data Manipulation | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Optimizer | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MariaDB | MDEV-398xx | Confirmed | Server | SEGV | [https://jira.mariadb.org/browse/MDEV-398xx](https://jira.mariadb.org/browse/MDEV-398xx) |
| MonetDB | #79xx | Confirmed | gdk | NPD | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | gdk | NPD | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/backends | NPD | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/backends | NPD | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/backends | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | AF | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | IPD | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/server | UAF | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |
| MonetDB | #79xx | Confirmed | sql/common | SEGV | [https://github.com/MonetDB/MonetDB/issues/79xx](https://github.com/MonetDB/MonetDB/issues/79xx) |


## 1. Download MySQL source code

Clone the MySQL source tree under `/root/SQLeek/sources`:

```bash
mkdir -p /root/SQLeek/sources
cd /root/SQLeek/sources

git clone --depth=200 https://github.com/mysql/mysql-server.git mysql
```

## 2. Configure the LLM

```bash
cp /root/SQLeek/config.env.example /root/SQLeek/config.env
vi /root/SQLeek/config.env
```

Set the following values:

```text
SQLEEK_LLM_ENABLED=1
SQLEEK_LLM_PROVIDER=openai
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-5.5
```

## 3. Build fuzzer image

Before running the MySQL demo, build the fuzzer image with the repository
script. creates a
versioned image named `sqleek-mysql:<git-short-sha>`.
```bash
cd /root/SQLeek
bash ./sqleek_pipeline/stage3_scheduler/docker/build.sh mysql
```

Verify that the image was created:

```bash
docker image ls 'sqleek-mysql'
```

## 4. MySQL demo

Run the MySQL demo:

```bash
cd /root/SQLeek
SQLEEK_SKIP_FUZZER_BUILD=1 bash ./run.sh mysql mysqldemo 60s
```

The default output is written to:

```text
sqleek_pipeline/stage3_scheduler/output/runs/mysql/mysqldemo/
```

The demo starts the container in the background. The generated SQL seeds and
static-analysis targets are mounted into the container, while fuzzing output,
logs, runtime files, and metadata are preserved on the host.

## 5. Optional Code static analysis

If Stage 0/1 artifacts are missing, install and configure the [CodeQL CLI](https://docs.github.com/en/code-security/codeql-cli/getting-started-with-the-codeql-cli) before running `run.sh`. The wrapper will then run the MySQL static-analysis commands automatically.
