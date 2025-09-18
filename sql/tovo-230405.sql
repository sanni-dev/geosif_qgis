CREATE SEQUENCE IF NOT EXISTS public.sys_id_kobo_doc_attachment
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER TABLE public.kobo_doc_attachment ALTER COLUMN  id TYPE character varying(25);
ALTER TABLE public.kobo_doc_attachment ALTER COLUMN  id SET DEFAULT getkey('kobo_doc_attachment'::character varying);