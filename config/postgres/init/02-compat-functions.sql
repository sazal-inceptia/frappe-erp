-- ====================================================================
-- 02-compat-functions.sql
-- ====================================================================
-- Provides standard MySQL/MariaDB compatibility functions in template1
-- so that legacy raw SQL queries in Frappe/ERPNext modules execute
-- seamlessly in PostgreSQL without throwing syntax or function errors.
-- ====================================================================

\c template1

-- 1. IFNULL(expr1, expr2) -> COALESCE(expr1, expr2)
CREATE OR REPLACE FUNCTION ifnull(anyelement, anyelement)
RETURNS anyelement AS $$
  SELECT COALESCE($1, $2);
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 2. IF(condition, true_val, false_val) -> CASE WHEN condition THEN true_val ELSE false_val END
-- Using anycompatible so mixed types like if(int, numeric, int) resolve automatically
CREATE OR REPLACE FUNCTION "if"(condition boolean, true_val anycompatible, false_val anycompatible)
RETURNS anycompatible AS $$
  SELECT CASE WHEN condition IS TRUE THEN true_val ELSE false_val END;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 2b. Overloaded IF for numeric and integer conditions (MySQL truthiness)
CREATE OR REPLACE FUNCTION "if"(condition integer, true_val anycompatible, false_val anycompatible)
RETURNS anycompatible AS $$
  SELECT CASE WHEN condition IS NOT NULL AND condition != 0 THEN true_val ELSE false_val END;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

CREATE OR REPLACE FUNCTION "if"(condition numeric, true_val anycompatible, false_val anycompatible)
RETURNS anycompatible AS $$
  SELECT CASE WHEN condition IS NOT NULL AND condition != 0 THEN true_val ELSE false_val END;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

CREATE OR REPLACE FUNCTION "if"(condition double precision, true_val anycompatible, false_val anycompatible)
RETURNS anycompatible AS $$
  SELECT CASE WHEN condition IS NOT NULL AND condition != 0 THEN true_val ELSE false_val END;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 3. DATEDIFF(date1, date2) -> difference in days as integer
CREATE OR REPLACE FUNCTION datediff(date1 anyelement, date2 anyelement)
RETURNS integer AS $$
  SELECT (date1::date - date2::date)::integer;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 4. DATE_ADD(date, interval)
CREATE OR REPLACE FUNCTION date_add(start_date timestamp, interval_val interval)
RETURNS timestamp AS $$
  SELECT start_date + interval_val;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 5. DATE_SUB(date, interval)
CREATE OR REPLACE FUNCTION date_sub(start_date timestamp, interval_val interval)
RETURNS timestamp AS $$
  SELECT start_date - interval_val;
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

-- 6. CURDATE() -> CURRENT_DATE
CREATE OR REPLACE FUNCTION curdate()
RETURNS date AS $$
  SELECT CURRENT_DATE;
$$ LANGUAGE SQL STABLE PARALLEL SAFE;

-- 7. UNIX_TIMESTAMP() -> bigint epoch seconds
CREATE OR REPLACE FUNCTION unix_timestamp()
RETURNS bigint AS $$
  SELECT EXTRACT(EPOCH FROM clock_timestamp())::bigint;
$$ LANGUAGE SQL STABLE PARALLEL SAFE;

CREATE OR REPLACE FUNCTION unix_timestamp(ts timestamp)
RETURNS bigint AS $$
  SELECT EXTRACT(EPOCH FROM ts)::bigint;
$$ LANGUAGE SQL STABLE PARALLEL SAFE;

-- 8. MONTHNAME(date/timestamp) -> full English month name (e.g. 'January')
CREATE OR REPLACE FUNCTION monthname(d date)
RETURNS text AS $$
  SELECT trim(to_char(d, 'Month'));
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

CREATE OR REPLACE FUNCTION monthname(ts timestamp)
RETURNS text AS $$
  SELECT trim(to_char(ts, 'Month'));
$$ LANGUAGE SQL IMMUTABLE PARALLEL SAFE;

\echo 'MySQL/MariaDB compatibility functions registered in template1.'
