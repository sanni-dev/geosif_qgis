CREATE INDEX kobo_form_data_json_parcelle_id_commune ON kobo_form_data((json->>'description_du_terrain/commune_parcelle'));
CREATE INDEX kobo_form_data_json_parcelle_id ON kobo_form_data((json->>'collecteur/parcelle_id'));
CREATE INDEX kobo_form_data_json_parcelle_id_txt ON kobo_form_data((json->>'collecteur/parcelle_id_txt'));
