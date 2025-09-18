CREATE TABLE IF NOT EXISTS public.zone_non_cf
(
    id serial NOT NULL,
    type character varying(50) COLLATE pg_catalog."default",
    geom geometry(MultiPolygon,29701),
    CONSTRAINT pk_zone_non_cf PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.zone_non_cf
    OWNER to postgres;