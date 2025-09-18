CREATE SEQUENCE IF NOT EXISTS public.sys_id_statut_liasse
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE public.sys_id_statut_liasse
    OWNER TO postgres;


CREATE TABLE IF NOT EXISTS public.statut_liasse
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT getkey('statut_liasse'::character varying),
    type character varying(254) COLLATE pg_catalog."default",
    CONSTRAINT pk_statut_liasse PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.statut_liasse
    OWNER to postgres;


INSERT INTO 
    public.statut_liasse (type)
VALUES
    ('Édité'),
    ('Imprimé');


ALTER TABLE IF EXISTS public.parcelle_liasse
    ADD COLUMN statut character varying(254);

ALTER TABLE IF EXISTS historique.hist_parcelle_liasse
    ADD COLUMN statut character varying(254);