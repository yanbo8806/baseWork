-- Repair only the custom view path produced by the pipe initializer; preserve customer-defined workflows.
UPDATE bpm_process_definition_info SET form_custom_view_path='/hrm/attendance/leave/AttendanceLeaveProcessDetail.vue' WHERE category='pipe_operations' AND form_custom_view_path='/pipe/workbench';
-- On a clean installation Flowable creates its tables at first application startup.
SET @pipe_form_repair = IF(EXISTS(SELECT 1 FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name='ACT_RE_MODEL'),
 'UPDATE ACT_RE_MODEL SET META_INFO_=JSON_SET(META_INFO_,''$.formCustomViewPath'',''/hrm/attendance/leave/AttendanceLeaveProcessDetail.vue'') WHERE KEY_=''hrm_attendance_leave'' AND CATEGORY_=''pipe_operations'' AND JSON_VALID(META_INFO_) AND JSON_UNQUOTE(JSON_EXTRACT(META_INFO_,''$.formCustomViewPath''))=''/pipe/workbench''', 'SELECT 1');
PREPARE pipe_form_statement FROM @pipe_form_repair;
EXECUTE pipe_form_statement;
DEALLOCATE PREPARE pipe_form_statement;
