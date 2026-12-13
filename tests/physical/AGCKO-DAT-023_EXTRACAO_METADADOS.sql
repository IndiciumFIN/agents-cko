-- AGCKO-DAT-023 | v0.2.0 | DRAFT_INTERNAL | PostgreSQL 17+ candidato
-- Somente leitura; executar em ambiente isolado com papel autorizado. Não extrai dados de linhas.
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT current_database() AS database_name, current_setting('server_version') AS server_version, transaction_timestamp() AS snapshot_at;
SELECT n.nspname AS schema_name,c.relname AS table_name,c.relkind,c.relrowsecurity,c.relforcerowsecurity,obj_description(c.oid,'pg_class') AS description
FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
WHERE n.nspname IN ('metadata','documents','policy','requirements','testing') AND c.relkind IN ('r','p','v','m') ORDER BY 1,2;
SELECT n.nspname AS schema_name,c.relname AS table_name,a.attnum AS ordinal,a.attname AS column_name,format_type(a.atttypid,a.atttypmod) AS physical_type,a.attnotnull,a.attidentity,a.attgenerated,pg_get_expr(d.adbin,d.adrelid) AS default_expression,col_description(c.oid,a.attnum) AS description
FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace LEFT JOIN pg_attrdef d ON d.adrelid=a.attrelid AND d.adnum=a.attnum
WHERE n.nspname IN ('metadata','documents','policy','requirements','testing') AND c.relkind IN ('r','p','v','m') AND a.attnum>0 AND NOT a.attisdropped ORDER BY 1,2,3;
SELECT n.nspname AS schema_name,c.relname AS table_name,k.conname,k.contype,k.convalidated,k.condeferrable,k.condeferred,k.conkey,k.confkey,rn.nspname AS referenced_schema,rc.relname AS referenced_table,pg_get_constraintdef(k.oid,true) AS definition
FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace LEFT JOIN pg_class rc ON rc.oid=k.confrelid LEFT JOIN pg_namespace rn ON rn.oid=rc.relnamespace WHERE n.nspname IN ('metadata','documents','policy','requirements','testing') ORDER BY 1,2,3;
SELECT n.nspname AS schema_name,c.relname AS table_name,i.relname AS index_name,x.indisunique,x.indisprimary,x.indisvalid,pg_get_indexdef(i.oid) AS definition FROM pg_index x JOIN pg_class c ON c.oid=x.indrelid JOIN pg_class i ON i.oid=x.indexrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('metadata','documents','policy','requirements','testing') ORDER BY 1,2,3;
SELECT schemaname,tablename,policyname,permissive,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname IN ('metadata','documents','policy','requirements','testing') ORDER BY 1,2,3;
COMMIT;
-- Compare normalizado com DAT-007/DAT-005; não interpretar ausência por falta de permissão como inexistência. Revisar grants, funções, triggers e exposição de defaults separadamente. NOT_RUN.
