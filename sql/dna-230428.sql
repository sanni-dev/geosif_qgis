ALTER TABLE IF EXISTS public.zone_particuliere
    RENAME TO zone_exclusion;

ALTER TABLE IF EXISTS public.ligne_particuliere
    RENAME TO ligne_exclusion;

ALTER TABLE public.zone_exclusion
    RENAME CONSTRAINT pk_zone_particuliere TO pk_zone_exclusion;

ALTER TABLE public.ligne_exclusion
    RENAME CONSTRAINT pk_ligne_particuliere TO pk_ligne_exclusion;
	
CREATE SEQUENCE IF NOT EXISTS public.sys_id_zone_particuliere
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;
	
CREATE TABLE IF NOT EXISTS public.zone_particuliere
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT getkey('zone_particuliere'::character varying),
    geom geometry(Polygon,29701),
    json_value json DEFAULT '{}'::json,
    json_correction json DEFAULT '{}'::json,
    CONSTRAINT pk_zone_particuliere PRIMARY KEY (id)
);

CREATE SEQUENCE IF NOT EXISTS public.sys_id_ligne_particuliere
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;
	
CREATE TABLE IF NOT EXISTS public.ligne_particuliere
(
    id character varying(25) NOT NULL DEFAULT getkey('ligne_particuliere'::character varying),
    geom geometry(MultiLineString,29701),
    json_value json DEFAULT '{}'::json,
    json_correction json DEFAULT '{}'::json,
    CONSTRAINT pk_ligne_particuliere PRIMARY KEY (id)
); 