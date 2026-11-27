-- Preserve stable arrival order when gateway samples share the same second.
ALTER TABLE work_pipe_telemetry ADD COLUMN sequence_no BIGINT NOT NULL AUTO_INCREMENT, ADD UNIQUE KEY uk_pipe_telemetry_sequence(sequence_no);
