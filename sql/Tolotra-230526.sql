ALTER TABLE IF EXISTS historique.hist_kobo_form_data
    ADD COLUMN kobo_form_data_status_id integer,
    ADD COLUMN validation_status json,
    ADD COLUMN controlled boolean;