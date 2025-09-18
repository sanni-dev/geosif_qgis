CREATE TABLE IF NOT EXISTS public.zone_particuliere
(
    id serial NOT NULL,
    type character varying(50) COLLATE pg_catalog."default",
    geom geometry(MultiPolygon,29701),
    CONSTRAINT pk_zone_particuliere PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.zone_particuliere
    OWNER to postgres;
    
    
CREATE TABLE IF NOT EXISTS public.ligne_particuliere
(
    id serial NOT NULL,
    type character varying(50) COLLATE pg_catalog."default",
    geom geometry(MultiLineString,29701),
    CONSTRAINT pk_ligne_particuliere PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.ligne_particuliere
    OWNER to postgres;