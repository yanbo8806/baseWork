SET NAMES utf8mb4;
SET @work_has_generation=(SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='work_workspace_report' AND column_name='job_generation');
SET @work_generation_sql=IF(@work_has_generation=0,'ALTER TABLE work_workspace_report ADD COLUMN job_generation INT NOT NULL DEFAULT 0','SELECT 1');
PREPARE work_generation_stmt FROM @work_generation_sql;
EXECUTE work_generation_stmt;
DEALLOCATE PREPARE work_generation_stmt;
