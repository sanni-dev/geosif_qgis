CREATE SEQUENCE IF NOT EXISTS historique.sys_id_hist_parcelle_liasse
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE historique.sys_id_hist_parcelle_liasse
    OWNER TO postgres;

CREATE TABLE IF NOT EXISTS historique.hist_parcelle_liasse
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT historique.getkey('hist_parcelle_liasse'::character varying),
    id_parcelle character varying(25) COLLATE pg_catalog."default" NOT NULL,
    id_liasse character varying(25) COLLATE pg_catalog."default" NOT NULL,
    user_name character varying(254) COLLATE pg_catalog."default" NOT NULL,
    modify_at date,
    date_debut date,
    date_fin date,
    file_basename character varying(255) COLLATE pg_catalog."default" NOT NULL,
    version integer NOT NULL,
    CONSTRAINT pk_hist_parcelle_liasse PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS historique.hist_parcelle_liasse
    OWNER to postgres;