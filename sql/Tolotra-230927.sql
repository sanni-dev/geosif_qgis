CREATE TABLE IF NOT EXISTS public.folder_location
(
    id_parcelle character varying(25) COLLATE pg_catalog."default" NOT NULL,
    atelier boolean NOT NULL DEFAULT false,
    bureau boolean NOT NULL DEFAULT true,
    terrain boolean NOT NULL DEFAULT false,
    CONSTRAINT pk_folder_location PRIMARY KEY (id_parcelle)
)

TABLESPACE pg_default;

INSERT INTO public.folder_location (id_parcelle)
SELECT id from public.parcelle;


CREATE OR REPLACE VIEW public.folder_location_geom
 AS
SELECT p.id, 
CASE
  WHEN fl.atelier THEN 'atelier'
  WHEN fl.bureau THEN 'bureau'
  WHEN fl.terrain THEN 'terrain'
  ELSE 'bureau'
 END AS dossier_location, p.geom FROM parcelle p
INNER JOIN folder_location fl ON fl.id_parcelle = p.id;