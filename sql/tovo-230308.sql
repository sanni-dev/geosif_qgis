CREATE SEQUENCE IF NOT EXISTS public.sys_id_kobo_form_empty
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;
    
ALTER TABLE public.kobo_form_data DROP CONSTRAINT fk_kobo_for_associati_kobo ;
ALTER TABLE public.kobo_form_data ALTER COLUMN  kobo_form_empty_id TYPE character varying(25);

ALTER TABLE public.main_metadata DROP CONSTRAINT fk_main_met_associati_kobo_for ;
ALTER TABLE public.main_metadata ALTER COLUMN  kobo_form_empty_id TYPE character varying(25);

ALTER TABLE public.kobo_form_empty ALTER COLUMN  id TYPE character varying(25);
ALTER TABLE public.kobo_form_empty ALTER COLUMN  id SET DEFAULT getkey('kobo_form_empty'::character varying);

ALTER TABLE public.kobo_form_data ALTER COLUMN  id SET DEFAULT getkey('kobo_form_data'::character varying);

ALTER TABLE IF EXISTS public.kobo_form_data
    ADD CONSTRAINT fk_kobo_for_associati_kobo FOREIGN KEY (kobo_form_empty_id)
    REFERENCES public.kobo_form_empty (id) MATCH SIMPLE
    ON UPDATE CASCADE
    ON DELETE CASCADE;

ALTER TABLE IF EXISTS public.main_metadata
    ADD CONSTRAINT fk_main_met_associati_kobo_for FOREIGN KEY (kobo_form_empty_id)
    REFERENCES public.kobo_form_empty (id) MATCH SIMPLE
    ON UPDATE CASCADE
    ON DELETE CASCADE;

ALTER TABLE kobo_form_empty ALTER COLUMN allows_sms DROP NOT NULL;
ALTER TABLE kobo_form_empty ALTER COLUMN sms_id_string DROP NOT NULL;

ALTER TABLE public.kobo_form_data DISABLE TRIGGER tri_form_opp;
