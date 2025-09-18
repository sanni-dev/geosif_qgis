
CREATE TABLE IF NOT EXISTS public.barcode
(
    id_lot character varying(25) COLLATE pg_catalog."default" NOT NULL,
    total integer NOT NULL,
    CONSTRAINT pk_barcode PRIMARY KEY (id_lot)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.barcode
    OWNER to postgres;
    
    