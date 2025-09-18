ALTER TABLE IF EXISTS public.parcelle_liasse
    ADD COLUMN file_basename character varying(255) COLLATE pg_catalog."default" NOT NULL;