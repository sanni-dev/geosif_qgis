CREATE SEQUENCE IF NOT EXISTS public.certificat_foncier_id_seq
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;
    
CREATE TABLE IF NOT EXISTS public.certificat_foncier
(
    id integer NOT NULL DEFAULT nextval('certificat_foncier_id_seq'::regclass),
    id_parcelle character varying(25) COLLATE pg_catalog."default",
    numero_cf character varying(254) COLLATE pg_catalog."default" NOT NULL,
    date_edit timestamp with time zone NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_certificat_foncier PRIMARY KEY (id),
    CONSTRAINT fk_cf_to_parcelle FOREIGN KEY (id_parcelle)
        REFERENCES public.parcelle(id) MATCH SIMPLE
        ON UPDATE CASCADE
        ON DELETE CASCADE
)
TABLESPACE pg_default;