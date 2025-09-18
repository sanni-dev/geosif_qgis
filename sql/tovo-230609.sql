ALTER SEQUENCE kobo_form_data_status_id_seq RESTART WITH 10;

INSERT INTO public.kobo_form_data_status (
	json
) VALUES ('{ "value": "cqe_en_cours", "label": "CQE en cours", "color": "#ff8c00" }'), 
	     ('{ "value": "cqe_ok", "label": "CQE OK", "color": "#00ff00" }'),
	     ('{ "value": "cqe_nok", "label": "CQE NOK", "color": "#ff0000" }');