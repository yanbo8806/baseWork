-- Stable inspection ordering keeps a later failed retest from being bypassed by an older passing sample.
ALTER TABLE work_pipe_inspection ADD COLUMN sequence_no BIGINT NOT NULL AUTO_INCREMENT, ADD UNIQUE KEY uk_pipe_inspection_sequence(sequence_no);
