# SQL statements that appear in the new and changed tests of 0.62.0 (inputs of verified_stmt / one_statement_parses_to / parse_sql_statements style checks), per test file
# Most of them show syntax that has to parse; the expected ASTs are described by ast-and-api-changes.rs and the changelog. Some are negative inputs that the tests expect to fail to parse: those lines end with a note in square brackets (`[must be rejected ...]`, or which dialects must reject it). The note is not part of the SQL.

## sqlparser_bigquery.rs
    CREATE EXTERNAL TABLE dataset_id.table1 (hvr_tx_seq STRING) OPTIONS(format = 'CSV')
    CREATE EXTERNAL TABLE dataset_id.table1 (hvr_tx_seq STRING) OPTIONS(format = 'CSV', allow_quoted_newlines = true, encoding = 'UTF8')
    CREATE SNAPSHOT TABLE dataset_id.table1 CLONE dataset_id.table2
    CREATE SNAPSHOT TABLE IF NOT EXISTS dataset_id.table1 CLONE dataset_id.table2
    CREATE SNAPSHOT TABLE dataset_id.table1 CLONE dataset_id.table2 FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
    CREATE SNAPSHOT TABLE dataset_id.table1 CLONE dataset_id.table2 OPTIONS(expiration_timestamp = TIMESTAMP '2025-01-01 00:00:00 UTC', friendly_name = 'my_table')
    CREATE SNAPSHOT TABLE IF NOT EXISTS dataset_id.table1 CLONE dataset_id.table2 FOR SYSTEM_TIME AS OF TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR) OPTIONS(expiration_timestamp = TIMESTAMP '2025-01-01 00:00:00 UTC')

## sqlparser_clickhouse.rs
    CREATE TABLE IF NOT EXISTS "MyTable" (`col1` Int64, `col2` Int32)
    CREATE TABLE IF NOT EXISTS "MyTable" (`col1` INT64, `col2` Int32)
    CREATE TABLE t (a INT) ENGINE = MergeTree ORDER BY a PARTITION BY a
    CREATE TABLE t (a INT) ENGINE = MergeTree ORDER BY a PARTITION BY a % 64
    CREATE TABLE t (d DATE) ENGINE = MergeTree ORDER BY d PARTITION BY toYYYYMM(d)
    CREATE TABLE t (a INT) ENGINE = MergeTree ORDER BY a PARTITION BY   [must be rejected: parse error]
    SELECT x FROM t ARRAY JOIN arr AS x
    SELECT x FROM t JOIN u ON t.id = u.id ARRAY JOIN arr AS x
    SELECT x FROM t ARRAY JOIN   [must be rejected: parse error]
    SELECT x FROM t LEFT ARRAY JOIN arr AS x
    SELECT x FROM t INNER ARRAY JOIN arr AS x

## sqlparser_common.rs
    SELECT t.* AS all_cols FROM t
    SELECT t.* all_cols FROM t
    SELECT t.* all_cols, other_col FROM t
    SELECT t.* AS all_cols, other_col FROM t
    SELECT * AS all_cols FROM t
    SELECT * all_cols FROM t
    SELECT a.id, b.* AS b_cols FROM a JOIN b ON (a.id = b.a_id)
    SELECT a.id, b.* b_cols FROM a JOIN b ON (a.id = b.a_id)
    SELECT TRIM('  xyz  ', ' ')
    SELECT TRIM('xyz', 'a')   [parses where `supports_comma_separated_trim()` is true; every other dialect must reject it with `Expected: ), found: ,`]
    SELECT * FROM t PIVOT(SUM(1) FOR a.abc IN (1 x, 'two' y, three z))
    SELECT * FROM t PIVOT(SUM(1) FOR a.abc IN (1 AS x, 'two' AS y, three AS z))
    SELECT * FROM t PIVOT(SUM(1) x, COUNT(42) y FOR a.abc IN (1))
    SELECT * FROM t PIVOT(SUM(1) AS x, COUNT(42) AS y FOR a.abc IN (1))
    EXEC ('name')
    EXECUTE ('name')
    SELECT a, b FROM t GROUP BY GROUPING SETS (a, b, c)
    SELECT a, b FROM t GROUP BY GROUPING SETS ((a), (b), (c))
    SELECT a, b FROM t GROUP BY GROUPING SETS ((a, b), c)
    SELECT a, b FROM t GROUP BY GROUPING SETS ((a, b), (c))
    INSERT INTO (SELECT employee_id, last_name FROM employees) VALUES (207, 'Gregory')
    INSERT INTO (SELECT foo_t.id, foo_t.val FROM foo_t) SELECT 10, 20 FROM dual
    INSERT INTO (SELECT foo_t.id, foo_t.val FROM foo_t) (id, val) SELECT 10, 20 FROM dual
    SHOW CATALOGS
    SHOW CATALOGS LIKE '%abc'
    SHOW DATABASES LIKE '%abc'
    SHOW SCHEMAS LIKE '%abc'
    SELECT pk FROM tab0 WHERE {where_clause}
    WITH test AS (FROM t SELECT a) FROM test SELECT 1
    SELECT f.* EXCLUDE (f.account_canonical_id, f.amount) FROM t AS f
    SELECT f.* EXCLUDE (account_canonical_id) FROM t AS f
    SELECT f.* EXCLUDE (col1, col2) FROM t AS f
    SELECT 'M' 'y' 'S' 'q' 'l'
    SET AUTHORIZATION TIME TIME   [must be rejected: parse error]
    SET AUTHORIZATION without a scope modifier (e.g. SESSION) should error
    SELECT HASH(* EXCLUDE(col1)) FROM t
    SELECT HASH(* EXCLUDE (col1)) FROM t
    SELECT stack(2, 'a', 'b', 'c', 'd') AS (col1, col2)
    SELECT stack(2, 'a', 'b', 'c', 'd') AS (col1, col2) FROM t
    SELECT stack(2, 'a', 'b') AS (col1, col2)   [also used as a negative case: dialects whose `supports_select_item_multi_column_alias()` is false must reject it]
    SELECT xml FROM t

## sqlparser_databricks.rs
    SHOW CATALOGS
    SHOW TERSE CATALOGS
    SHOW CATALOGS HISTORY
    SHOW CATALOGS LIKE 'pay*'
    SHOW CATALOGS 'pay*'
    SHOW CATALOGS STARTS WITH 'pay'
    SHOW CATALOGS LIMIT 10
    SHOW CATALOGS HISTORY STARTS WITH 'pay'
    SHOW TERSE CATALOGS HISTORY IN ACCOUNT
    OPTIMIZE my_table
    OPTIMIZE db.my_table
    OPTIMIZE catalog.db.my_table
    OPTIMIZE my_table WHERE date = '2023-01-01'
    OPTIMIZE my_table WHERE date >= '2023-01-01' AND date < '2023-02-01'
    OPTIMIZE my_table ZORDER BY (col1)
    OPTIMIZE my_table ZORDER BY (col1, col2)
    OPTIMIZE my_table ZORDER BY (col1, col2, col3)
    OPTIMIZE my_table WHERE date = '2023-01-01' ZORDER BY (col1)
    OPTIMIZE my_table WHERE date >= '2023-01-01' ZORDER BY (col1, col2)
    OPTIMIZE my_table WHERE date = '2023-01-01' ZORDER BY (col1, col2)
    OPTIMIZE my_table ZORDER BY   [must be rejected with the error `Expected: (, found: EOF`]
    OPTIMIZE my_table ZORDER BY ()   [must be rejected with the error `Expected: an expression, found: )`]
    CREATE TABLE t (col1 STRING, col2 INT) PARTITIONED BY (col1)
    CREATE TABLE t (col1 STRING, col2 INT, col3 DATE) PARTITIONED BY (col1, col2)
    CREATE TABLE t (name STRING) PARTITIONED BY (year INT, month INT)
    CREATE TABLE t (id INT, name STRING) PARTITIONED BY (region, year INT)
    CREATE TABLE t (col1 STRING) PARTITIONED BY (col1)
    CREATE TABLE t (name STRING) PARTITIONED BY (year INT)
    CREATE TABLE t (col1 STRUCT<field1: STRING, field2: INT>)
    CREATE TABLE t (col1 STRUCT<field1 STRING, field2 INT>)
    CREATE TABLE t (col1 ARRAY<STRUCT<finish_flag: STRING, survive_flag: STRING, score: INT>>)
    CREATE TABLE t (col1 ARRAY<STRUCT<finish_flag STRING, survive_flag STRING, score INT>>)
    CREATE TABLE t (col1 STRUCT<a: INT, b: STRING>, col2 STRUCT<x: DOUBLE>)
    CREATE TABLE t (col1 STRUCT<a INT, b STRING>, col2 STRUCT<x DOUBLE>)
    CREATE TABLE t (col1 STRUCT<outer: STRUCT<inner: STRING>>)
    CREATE TABLE t (col1 STRUCT<outer STRUCT<inner STRING>>)
    CREATE TABLE t (col1 STRUCT<items: ARRAY<INT>, name: STRING>)
    CREATE TABLE t (col1 STRUCT<items ARRAY<INT>, name STRING>)
    SELECT raw:owner, RAW:owner FROM store_data
    SELECT raw:OWNER AS case_insensitive, raw:['OWNER'] AS case_sensitive FROM store_data
    SELECT raw:`zip code`, raw:`Zip Code`, raw:['fb:testid'] FROM store_data
    SELECT raw:store.bicycle FROM store_data
    SELECT raw:store['bicycle'], raw:store['BICYCLE'] FROM store_data
    SELECT raw:store.fruit[0], raw:store.fruit[1] FROM store_data
    SELECT raw:store.book[*].isbn FROM store_data
    SELECT raw:store.bicycle.price::double FROM store_data
    SELECT raw:store.bicycle.price::DOUBLE FROM store_data
    SELECT * FROM catalog.schema.1st_table
    SELECT * FROM a.b.1c
    WITH cte (SELECT 1) SELECT * FROM cte   [parses where `supports_cte_without_as()` is true (Databricks and Generic); every other dialect must reject it]
    WITH cte AS (SELECT 1) SELECT * FROM cte
    WITH a AS (SELECT 1), b (SELECT 2) SELECT * FROM a, b
    WITH a AS (SELECT 1), b AS (SELECT 2) SELECT * FROM a, b
    WITH cte (col1, col2) (SELECT 1, 2) SELECT * FROM cte
    WITH cte (col1, col2) AS (SELECT 1, 2) SELECT * FROM cte

## sqlparser_mssql.rs
    THROW 51000, 'Record does not exist.', 1
    THROW @ErrorNumber, @ErrorMessage, @ErrorState
    WAITFOR DELAY '00:00:05'
    WAITFOR TIME '14:30:00'
    WAITFOR DELAY @WaitTime
    WAITFOR '00:00:05'   [must be rejected: parse error]
    ROLLBACK TRAN
    select 1 declare @x as int
    select 1 exec sp_who
    select 1 insert into t values (1)
    select 1 update t set col=1
    select 1 delete from t
    select 1 drop table t
    select 1 create table t (id int)
    select 1 alter table t add col int
    select 1 return
    select * from t declare @x as int
    select * from t drop table t
    select * from t create table u (id int)
    select * from t exec sp_who
    EXEC (@sql) should parse
    EXEC (@sql) DROP TABLE #tmp
    EXEC (@sql) followed by DROP TABLE should parse
    EXEC ('SELECT * FROM ' + @TableName + ' WHERE 1=1')
    EXEC with string concatenation should parse
    INSERT INTO customers (name, email) OUTPUT INSERTED.id, INSERTED.name VALUES ('John', 'john@example.com')
    INSERT INTO customers (name, email) OUTPUT INSERTED.id, INSERTED.name INTO @new_ids VALUES ('John', 'john@example.com')
    DELETE FROM customers OUTPUT DELETED.* WHERE id = 1
    DELETE FROM customers OUTPUT DELETED.id, DELETED.name INTO @deleted_rows WHERE active = 0
    UPDATE employees SET salary = salary * 1.1 OUTPUT INSERTED.id, DELETED.salary, INSERTED.salary WHERE department = 'Engineering'
    UPDATE employees SET salary = salary * 1.1 OUTPUT INSERTED.id, DELETED.salary, INSERTED.salary INTO @changes WHERE department = 'Engineering'
    SELECT t1.a COLLATE Latin1_General_CI_AS FROM t1
    SELECT CEILING($123.45)
    SELECT $123.45

## sqlparser_mysql.rs
    SHOW PROCESSLIST
    SHOW FULL PROCESSLIST
    CREATE TABLE foo (x INT UNIQUE KEY)
    CREATE TABLE foo (x INT KEY)
    CREATE TABLE foo (x INT PRIMARY KEY)
    UPDATE foo SET bar = false WHERE foo = true ORDER BY foo ASC
    UPDATE foo SET bar = false WHERE foo = true ORDER BY foo ASC LIMIT 10
    SELECT /*abc+ text */ 1
    SELECT /*+ A */ /*x2+ B */ 1
    SELECT /*+ A */ /* Regular comment */ /*x2+ B */ 1
    INSERT /*abc+ append */ INTO t2 VALUES (2)
    UPDATE /*abc+ PARALLEL */ table_name SET column1 = 1
    DELETE /*abc+ ENABLE_DML */ FROM table_name
    SELECT 'MySql'

## sqlparser_oracle.rs
    SELECT /*+one two three*/ /*+four five six*/ 1 FROM dual
    SELECT /*one two three*/ /*+four five six*/ 1 FROM dual
    SELECT /*+four five six*/ 1 FROM dual
    SELECT --abc+ text  1 FROM dual
    INSERT INTO foo_t t (t.id, t.val) SELECT 1, 2 FROM dual
    INSERT INTO t default SELECT 'a' FROM dual   [must be rejected: `default` is not an INSERT table alias; error `Expected: SELECT, VALUES, or a subquery in the query body, found: default`]
    INSERT INTO t SELECT 'a' FROM dual
    INSERT INTO dual WITH w AS (SELECT 1 AS y FROM dual) SELECT y FROM w
    INSERT INTO t VALUES (1)

## sqlparser_postgres.rs
    CREATE TABLE new (LIKE old INCLUDING DEFAULTS)
    CREATE TABLE new (LIKE old EXCLUDING DEFAULTS)
    ALTER TABLE tab ADD CONSTRAINT c PRIMARY KEY USING INDEX my_index
    ALTER TABLE tab ADD CONSTRAINT c UNIQUE USING INDEX my_index
    ALTER TABLE tab ADD PRIMARY KEY USING INDEX my_index
    ALTER TABLE tab ADD UNIQUE USING INDEX my_index
    ALTER TABLE tab ADD CONSTRAINT c PRIMARY KEY USING INDEX my_index DEFERRABLE
    ALTER TABLE tab ADD CONSTRAINT c UNIQUE USING INDEX my_index NOT DEFERRABLE INITIALLY IMMEDIATE
    ALTER TABLE tab ADD CONSTRAINT c PRIMARY KEY USING INDEX my_index DEFERRABLE INITIALLY DEFERRED
    CREATE COLLATION test3 (provider = icu, lc_collate = 'en_US.utf8')
    CREATE COLLATION test4 FROM nonsense
    CREATE COLLATION testx (provider = icu, locale = 'nonsense-nowhere')
    ALTER COLLATION test1 RENAME TO test11
    ALTER COLLATION test11 OWNER TO regress_test_role
    ALTER COLLATION test11 SET SCHEMA test_schema
    ALTER COLLATION "en-x-icu" REFRESH VERSION
    DROP COLLATION test0
    DROP COLLATION IF EXISTS test0
    COMMENT ON COLLATION test0 IS 'US English'
    CREATE COLLATION testx (provider = icu, locale = '@colStrength=primary;nonsense=yes')
    DROP COLLATION testx
    CREATE COLLATION test5 FROM test0
    ALTER COLLATION test0 RENAME TO test11
    ALTER COLLATION test1 RENAME TO test22
    ALTER COLLATION test11 OWNER TO nonsense
    DROP COLLATION test0, test_schema.test11, test5
    COPY bitwise_test FROM STDIN NULL 'null'
    COPY varbit_table FROM STDIN
    COPY bit_table FROM STDIN
    COPY copytest2 (test) FROM STDIN
    COPY copytest3 FROM STDIN CSV HEADER
    COPY copytest4 FROM STDIN (HEADER)
    COPY parted_copytest FROM STDIN
    COPY tab_progress_reporting FROM STDIN
    COPY oversized_column_default FROM STDIN
    COPY x (a, b, c, d, e) FROM STDIN
    COPY header_copytest (c, a) FROM STDIN
    COPY atest5 (two) FROM STDIN
    COPY main_table (a, b) FROM STDIN
    SELECT xml '<foo/>'
    CREATE FUNCTION get_users() RETURNS SETOF TEXT LANGUAGE sql AS 'SELECT name FROM users'
    CREATE FUNCTION get_ids() RETURNS SETOF INTEGER LANGUAGE sql AS 'SELECT id FROM users'
    CREATE FUNCTION get_all() RETURNS SETOF my_schema.
    CREATE FUNCTION get_rows() RETURNS SETOF RECORD LANGUAGE sql AS 'SELECT * FROM t'
    CREATE FUNCTION get_names() RETURNS SETOF TEXT LANGUAGE sql AS 'SELECT name FROM t'
    SELECT MAX(interval) FROM tbl
    ALTER AGGREGATE alt_func1(int) RENAME TO alt_func3
    ALTER AGGREGATE alt_func1(INT) RENAME TO alt_func3
    ALTER AGGREGATE alt_func1(int) OWNER TO regress_alter_generic_user3
    ALTER AGGREGATE alt_func1(INT) OWNER TO regress_alter_generic_user3
    ALTER AGGREGATE alt_func1(int) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_func1(INT) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_agg1(int) RENAME TO alt_agg2
    ALTER AGGREGATE alt_agg1(INT) RENAME TO alt_agg2
    ALTER AGGREGATE alt_agg1(int) RENAME TO alt_agg3
    ALTER AGGREGATE alt_agg1(INT) RENAME TO alt_agg3
    ALTER AGGREGATE alt_agg2(int) OWNER TO regress_alter_generic_user2
    ALTER AGGREGATE alt_agg2(INT) OWNER TO regress_alter_generic_user2
    ALTER AGGREGATE alt_agg2(int) OWNER TO regress_alter_generic_user3
    ALTER AGGREGATE alt_agg2(INT) OWNER TO regress_alter_generic_user3
    ALTER AGGREGATE alt_agg2(int) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_agg2(INT) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_order(int ORDER BY text) RENAME TO alt_order2
    ALTER AGGREGATE alt_order(INT ORDER BY TEXT) RENAME TO alt_order2
    ALTER AGGREGATE alt_order_only(ORDER BY int) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_order_only(ORDER BY INT) SET SCHEMA alt_nsp2
    ALTER AGGREGATE alt_star(*) OWNER TO regress_alter_generic_user2
    ALTER FUNCTION alt_func1(int) RENAME TO alt_func2
    ALTER FUNCTION alt_func1(INT) RENAME TO alt_func2
    ALTER FUNCTION alt_func1(int) RENAME TO alt_func3
    ALTER FUNCTION alt_func1(INT) RENAME TO alt_func3
    ALTER FUNCTION alt_func2(int) OWNER TO regress_alter_generic_user2
    ALTER FUNCTION alt_func2(INT) OWNER TO regress_alter_generic_user2
    ALTER FUNCTION alt_func2(int) OWNER TO regress_alter_generic_user3
    ALTER FUNCTION alt_func2(INT) OWNER TO regress_alter_generic_user3
    ALTER FUNCTION alt_func2(int) SET SCHEMA alt_nsp1
    ALTER FUNCTION alt_func2(INT) SET SCHEMA alt_nsp1
    ALTER FUNCTION alt_func2(int) SET SCHEMA alt_nsp2
    ALTER FUNCTION alt_func2(INT) SET SCHEMA alt_nsp2
    ALTER FUNCTION alt_func2(int) DEPENDS ON EXTENSION ext1
    ALTER FUNCTION alt_func2(INT) DEPENDS ON EXTENSION ext1
    ALTER FUNCTION alt_func2(int) NO DEPENDS ON EXTENSION ext1
    ALTER FUNCTION alt_func2(INT) NO DEPENDS ON EXTENSION ext1
    ALTER FUNCTION alt_func2 IMMUTABLE
    ALTER FUNCTION alt_func2(int) IMMUTABLE
    ALTER FUNCTION alt_func2(INT) IMMUTABLE
    ALTER FUNCTION alt_func2(int) STABLE
    ALTER FUNCTION alt_func2(INT) STABLE
    ALTER FUNCTION alt_func2(int) VOLATILE
    ALTER FUNCTION alt_func2(INT) VOLATILE
    ALTER FUNCTION alt_func2(int) CALLED ON NULL INPUT
    ALTER FUNCTION alt_func2(INT) CALLED ON NULL INPUT
    ALTER FUNCTION alt_func2(int) RETURNS NULL ON NULL INPUT
    ALTER FUNCTION alt_func2(INT) RETURNS NULL ON NULL INPUT
    ALTER FUNCTION alt_func2(int) STRICT
    ALTER FUNCTION alt_func2(INT) STRICT
    ALTER FUNCTION alt_func2(int) LEAKPROOF
    ALTER FUNCTION alt_func2(INT) LEAKPROOF
    ALTER FUNCTION alt_func2(int) NOT LEAKPROOF
    ALTER FUNCTION alt_func2(INT) NOT LEAKPROOF
    ALTER FUNCTION alt_func2(int) SECURITY DEFINER
    ALTER FUNCTION alt_func2(INT) SECURITY DEFINER
    ALTER FUNCTION alt_func2(int) EXTERNAL SECURITY INVOKER
    ALTER FUNCTION alt_func2(INT) EXTERNAL SECURITY INVOKER
    ALTER FUNCTION alt_func2(int) PARALLEL SAFE
    ALTER FUNCTION alt_func2(INT) PARALLEL SAFE
    ALTER FUNCTION alt_func2(int) PARALLEL RESTRICTED
    ALTER FUNCTION alt_func2(INT) PARALLEL RESTRICTED
    ALTER FUNCTION alt_func2(int) PARALLEL UNSAFE
    ALTER FUNCTION alt_func2(INT) PARALLEL UNSAFE
    ALTER FUNCTION alt_func2(int) COST 3.5
    ALTER FUNCTION alt_func2(INT) COST 3.5
    ALTER FUNCTION alt_func2(int) ROWS 42
    ALTER FUNCTION alt_func2(INT) ROWS 42
    ALTER FUNCTION alt_func2(int) SUPPORT pg_catalog.alt_support
    ALTER FUNCTION alt_func2(INT) SUPPORT pg_catalog.alt_support
    ALTER FUNCTION alt_func2(int) SET work_mem TO DEFAULT
    ALTER FUNCTION alt_func2(INT) SET work_mem = DEFAULT
    ALTER FUNCTION alt_func2(int) SET work_mem FROM CURRENT
    ALTER FUNCTION alt_func2(INT) SET work_mem FROM CURRENT
    ALTER FUNCTION alt_func2(int) SET search_path = pg_catalog, public
    ALTER FUNCTION alt_func2(INT) SET search_path = pg_catalog, public
    ALTER FUNCTION alt_func2(int) RESET work_mem
    ALTER FUNCTION alt_func2(INT) RESET work_mem
    ALTER FUNCTION alt_func2(int) RESET ALL
    ALTER FUNCTION alt_func2(INT) RESET ALL
    ALTER FUNCTION alt_func2(int) IMMUTABLE STRICT PARALLEL SAFE RESTRICT
    ALTER FUNCTION alt_func2(INT) IMMUTABLE STRICT PARALLEL SAFE RESTRICT
    ALTER FUNCTION alt_variadic(VARIADIC int[]) STABLE
    ALTER FUNCTION alt_variadic(VARIADIC INT[]) STABLE
    ALTER AGGREGATE alt_func1(INT) DEPENDS ON EXTENSION ext1   [must be rejected: parse error]
    ALTER AGGREGATE alt_func1(INT) NO DEPENDS ON EXTENSION ext1   [must be rejected: parse error]
    ALTER AGGREGATE alt_func1(OUT INT) OWNER TO joe   [must be rejected: parse error]
    ALTER AGGREGATE alt_func1(INOUT INT) OWNER TO joe   [must be rejected: parse error]
    ALTER AGGREGATE alt_func1(INT = 1) OWNER TO joe   [must be rejected: parse error]
    ALTER AGGREGATE alt_func1(INT) IMMUTABLE   [must be rejected: parse error]
    LOCK public.widgets IN EXCLUSIVE MODE
    LOCK TABLE public.widgets IN EXCLUSIVE MODE
    LOCK TABLE public.widgets NOWAIT
    LOCK TABLE ONLY public.widgets, analytics.events * IN SHARE ROW EXCLUSIVE MODE NOWAIT
    LOCK TABLE public.widgets IN {mode_sql} MODE

## sqlparser_redshift.rs
    CREATE TEMPORARY TABLE tmp_sbk_summary_pp DISTSTYLE KEY DISTKEY(bet_id) AS SELECT 1 AS bet_id
    CREATE TABLE t1 (c1 INT) DISTSTYLE AUTO
    CREATE TABLE t1 (c1 INT) DISTSTYLE EVEN
    CREATE TABLE t1 (c1 INT) DISTSTYLE KEY DISTKEY(c1)
    CREATE TABLE t1 (c1 INT) DISTSTYLE ALL
    COPY t1 FROM 's3://bucket/file.csv' CREDENTIALS 'aws_access_key_id=AK;aws_secret_access_key=SK' CSV
    CREATE TABLE t1 (c1 INT, c2 INT, c3 TIMESTAMP) SORTKEY(c3)
    CREATE TABLE t1 (c1 INT, c2 INT) SORTKEY(c1, c2)
    CREATE TABLE t1 DISTKEY(1) SORTKEY(1, 3) AS SELECT eventid, venueid, dateid, eventname FROM event
    CREATE TABLE t1 (c1 INT, c2 INT) DISTSTYLE KEY DISTKEY(c1) SORTKEY(c1, c2)
    ALTER TABLE users ALTER SORTKEY(created_at)
    ALTER TABLE users ALTER SORTKEY(c1, c2)
    CREATE TABLE public.users (id INT, name VARCHAR(255)) BACKUP YES
    CREATE TABLE staging.events (event_id INT) BACKUP NO
    CREATE TABLE public.users_backup_test BACKUP YES DISTSTYLE AUTO AS SELECT id, name, email FROM public.users
    SELECT FIRST_VALUE(1 IGNORE NULLS) OVER () FROM (SELECT 1) t
    SELECT FIRST_VALUE(1) IGNORE NULLS OVER () FROM (SELECT 1) t
    SELECT * FROM lineitem AS l (a, b, c) AT idx
    SELECT index, val FROM (SELECT array('AAA', 'BBB') AS val) AS b, b.val AS val AT index

## sqlparser_snowflake.rs
    CREATE TABLE IF NOT EXISTS my_table (a NUMBER(38, 0), b VARIANT) WITH STORAGE LIFECYCLE POLICY dba.global_settings.my_policy ON (a)
    CREATE TABLE my_table (a NUMBER(38, 0)) STORAGE LIFECYCLE POLICY my_policy ON (a, b)
    CREATE TABLE my_table (a NUMBER(38, 0)) WITH STORAGE LIFECYCLE POLICY my_policy ON (a, b)
    SELECT * FROM @stage/day=18/23.parquet
    SELECT * FROM @stage/0:18:23/23.parquet
    COPY INTO my_table FROM @stage/day=18/file.parquet
    COPY INTO my_table FROM @stage/0:18:23/file.parquet
    INSERT ALL INTO t1 SELECT n1, n2, n3 FROM src
    INSERT ALL INTO t1 INTO t2 SELECT n1, n2, n3 FROM src
    INSERT ALL INTO t1 (c1, c2, c3) SELECT n1, n2, n3 FROM src
    INSERT ALL INTO t1 (c1, c2, c3) VALUES (n2, n1, DEFAULT) SELECT n1, n2, n3 FROM src
    INSERT ALL INTO t1 INTO t1 (c1, c2, c3) VALUES (n2, n1, DEFAULT) INTO t2 (c1, c2, c3) INTO t2 VALUES (n3, n2, n1) SELECT n1, n2, n3 FROM src
    INSERT OVERWRITE ALL INTO t1 INTO t2 SELECT n1, n2, n3 FROM src
    INSERT ALL WHEN n1 > 100 THEN INTO t1 SELECT n1 FROM src
    INSERT ALL WHEN n1 > 100 THEN INTO t1 WHEN n1 > 10 THEN INTO t2 SELECT n1 FROM src
    INSERT ALL WHEN n1 > 10 THEN INTO t1 INTO t2 SELECT n1 FROM src
    INSERT ALL WHEN n1 > 100 THEN INTO t1 ELSE INTO t2 SELECT n1 FROM src
    INSERT ALL WHEN n1 > 100 THEN INTO t1 WHEN n1 > 10 THEN INTO t1 INTO t2 ELSE INTO t2 SELECT n1 FROM src
    INSERT FIRST WHEN n1 > 100 THEN INTO t1 WHEN n1 > 10 THEN INTO t1 INTO t2 ELSE INTO t2 SELECT n1 FROM src
    INSERT OVERWRITE ALL WHEN n1 > 100 THEN INTO t1 ELSE INTO t2 SELECT n1 FROM src
    INSERT ALL WHEN 1 = 1 THEN INTO t1 SELECT n1 FROM src
    INSERT ALL INTO t1 VALUES (n1, n2) SELECT n1, n2 FROM src
    INSERT ALL INTO t1 (c1, c2, c3) VALUES (n1, n2, DEFAULT) SELECT n1, n2 FROM src
    INSERT ALL INTO t1 (c1, c2, c3) VALUES (n1, NULL, n2) SELECT n1, n2 FROM src
    INSERT ALL INTO t1 VALUES ($1, $2) SELECT 1, 50 AS an_alias
    INSERT ALL INTO t1 INTO t2 (c1, c2) SELECT n1, n2 FROM src
    INSERT ALL WHEN n1 > 100 THEN INTO t1 WHEN n1 > 10 THEN INTO t2 INTO t3 ELSE INTO t4 SELECT n1 FROM src
    INSERT FIRST WHEN n1 > 100 THEN INTO t1 WHEN n1 > 10 THEN INTO t2 SELECT n1 FROM src
    INSERT OVERWRITE ALL INTO t1 INTO t2 SELECT n1 FROM src
    INSERT ALL INTO t1 VALUES (n1 + n2, n3 * 2, DEFAULT) SELECT n1, n2, n3 FROM src
    SELECT a FROM
    SELECT a FROM t CHANGES(INFORMATION => DEFAULT) AT(TIMESTAMP => TO_TIMESTAMP_TZ('2026-02-18 11:23:19.660000000'))
    SELECT a FROM t CHANGES(INFORMATION => APPEND_ONLY) AT(TIMESTAMP => TO_TIMESTAMP_TZ('2026-01-01 00:00:00'))
    SELECT a FROM t CHANGES(INFORMATION => DEFAULT) AT(OFFSET => -60)
    SELECT a FROM t CHANGES(INFORMATION => DEFAULT) AT(STATEMENT => '8e5d0ca9-005e-44e6-b858-a8f5b37c5726')
    BEGIN TRANSACTION
    BEGIN TRANSACTION; DROP TABLE IF EXISTS bla; COMMIT
    BEGIN; DROP TABLE IF EXISTS bla; COMMIT
    CREATE OR REPLACE VIEW bla COPY GRANTS AS (SELECT * FROM source)
    CREATE OR REPLACE SECURE VIEW bla COPY GRANTS AS (SELECT * FROM source)
    CREATE OR REPLACE VIEW bla COPY GRANTS (a, b) AS (SELECT a, b FROM source)
    SELECT t.$1, t.$2 FROM @mystage1(file_format => 'myformat', pattern => '.*data.*[.]csv.gz') t
    SELECT t.$1, t.$2 FROM @mystage1 t
    SELECT $1, $2 FROM @mystage1
    SELECT $1, $2 FROM @mystage1(file_format => 'myformat')

## sqlparser_spark.rs
    CREATE TABLE t (i INT, s STRING) USING parquet
    CREATE TABLE IF NOT EXISTS t (i INT) USING delta
    CREATE TABLE t (i INT) USING parquet LOCATION '/data/t'
    CREATE TABLE t (i INT, l BIGINT, f FLOAT, d DOUBLE, s STRING, b BOOLEAN) USING parquet
    CREATE TABLE t (id LONG, val LONG) USING parquet
    CREATE TABLE t (id BIGINT, val BIGINT) USING parquet
    CREATE TABLE t (arr ARRAY<INT>) USING parquet
    CREATE TABLE t (m MAP<STRING, INT>) USING parquet
    CREATE TABLE t (s STRUCT<name: STRING, age: INT, score: DOUBLE>) USING parquet
    CREATE TABLE t (s STRUCT<name STRING, age INT, score DOUBLE>) USING parquet
    CREATE TABLE t (arr ARRAY<STRUCT<name: STRING, value: INT>>) USING parquet
    CREATE TABLE t (m MAP<STRING, INT>, arr ARRAY<INT>) USING parquet
    CREATE TABLE t (grp STRING, d DECIMAL(10,2), flag BOOLEAN) USING parquet
    INSERT INTO t VALUES (1, 'a'), (2, 'b'), (3, 'c'), (NULL, 'd'), (1, NULL), (NULL, NULL)
    INSERT INTO t VALUES   (1, 10, 'a'),   (2, 20, 'a'),   (3, 30, 'b')
    INSERT INTO t VALUES (1, 10, 'a'), (2, 20, 'a'), (3, 30, 'b')
    SELECT filter(arr, x -> x > 2) FROM t
    SELECT filter(arr, (x, i) -> i > 0) FROM t
    SELECT transform(arr, x -> x * 2) FROM t
    SELECT c1 div c2 FROM t
    SELECT c1 DIV c2 FROM t
    SELECT 10 div 3
    SELECT 10 DIV 3
    SELECT named_struct('x', a, 'y', b, 'z', c) FROM t
    SELECT struct(a, b, c) FROM t
    SELECT STRUCT(a, b, c) FROM t
    SELECT COUNT(*) FILTER (WHERE i > 0), SUM(val) FILTER (WHERE val IS NOT NULL) FROM t
    SELECT grp, SUM(i) FILTER (WHERE flag = true) FROM t GROUP BY grp ORDER BY grp
    SELECT LAG(val) IGNORE NULLS OVER (ORDER BY id) AS lag_val FROM t
    SELECT LEAD(val) IGNORE NULLS OVER (PARTITION BY grp ORDER BY id) AS lead_val FROM t
    SELECT LAG(val, 2, -1) OVER (ORDER BY id) AS lag_val FROM t
    SELECT CASE WHEN i = 1 THEN 'one' WHEN i = 2 THEN 'two' ELSE 'other' END FROM t
    SELECT CASE i WHEN 1 THEN 'one' WHEN 2 THEN 'two' END FROM t
    SELECT cast(i AS BIGINT), cast(i AS DOUBLE), cast(i AS STRING) FROM t
    SELECT CAST(i AS BIGINT), CAST(i AS DOUBLE), CAST(i AS STRING) FROM t
    SELECT cast('2020-01-01' AS TIMESTAMP)
    SELECT CAST('2020-01-01' AS TIMESTAMP)
    SELECT cast('2020-01-01T12:34:56' AS TIMESTAMP)
    SELECT CAST('2020-01-01T12:34:56' AS TIMESTAMP)
    SELECT cast('NaN' AS FLOAT), cast('Infinity' AS DOUBLE)
    SELECT CAST('NaN' AS FLOAT), CAST('Infinity' AS DOUBLE)
    SELECT count(*), count(i), count(s) FROM t
    SELECT grp, count(*), count(i) FROM t GROUP BY grp ORDER BY grp
    SELECT avg(i), avg(l), avg(f), avg(d) FROM t
    SELECT bit_and(i), bit_or(i), bit_xor(i) FROM t
    SELECT a + b, a - b, a * b, a / b, a % b FROM t
    SELECT negative(col1), -(col1) FROM t
    SELECT s FROM t WHERE s LIKE 'foo%'
    SELECT substring(s, 1, 3) FROM t
    SELECT SUBSTRING(s, 1, 3) FROM t

## sqlparser_sqlite.rs
    SELECT 1 REGEXP   [must be rejected: parse error]
    SELECT 1 MATCH   [must be rejected: parse error]
