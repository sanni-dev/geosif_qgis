-- SEQUENCE: public.info_point_controle_id_seq

-- DROP SEQUENCE IF EXISTS public.info_point_controle_id_seq;

CREATE SEQUENCE IF NOT EXISTS public.info_point_controle_id_seq
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE public.info_point_controle_id_seq
    OWNER TO postgres;
	
	
	

-- SEQUENCE: public.point_controle_id_seq

-- DROP SEQUENCE IF EXISTS public.point_controle_id_seq;

CREATE SEQUENCE IF NOT EXISTS public.sys_id_point_controle
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE public.sys_id_point_controle
    OWNER TO postgres;
	
	
	


-- SEQUENCE: public.type_erreur_id_seq

-- DROP SEQUENCE IF EXISTS public.type_erreur_id_seq;

CREATE SEQUENCE IF NOT EXISTS public.type_erreur_id_seq
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE public.type_erreur_id_seq
    OWNER TO postgres;






-- Table: public.point_controle

-- DROP TABLE IF EXISTS public.point_controle;

CREATE TABLE IF NOT EXISTS public.point_controle
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT getkey('point_controle'::character varying),
    geom geometry(Point,29701),
    json_value json DEFAULT '{}'::json,
    json_correction json DEFAULT '{}'::json,
    CONSTRAINT pk_point_controle PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.point_controle
    OWNER to postgres;
	
	
	

CREATE TABLE IF NOT EXISTS public.info_point_controle
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT nextval('info_point_controle_id_seq'::regclass),
    id_parcelle character varying(25) COLLATE pg_catalog."default",
    type_erreur character varying COLLATE pg_catalog."default",
    observation character varying COLLATE pg_catalog."default" NOT NULL,
    id_point_controle character varying(25) COLLATE pg_catalog."default" UNIQUE NOT NULL,
    CONSTRAINT info_point_controle_pkey PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.info_point_controle
    OWNER to postgres;

CREATE INDEX IF NOT EXISTS fki_fk_id_parcelle
    ON public.info_point_controle USING btree
    (id_parcelle COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;

	
	
	
	

-- Table: public.type_erreur

-- DROP TABLE IF EXISTS public.type_erreur;

CREATE TABLE IF NOT EXISTS public.type_erreur
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT nextval('type_erreur_id_seq'::regclass),
    label_erreur character varying(255) COLLATE pg_catalog."default",
    CONSTRAINT type_erreur_pkey PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.type_erreur
    OWNER to postgres;
	
	
	

