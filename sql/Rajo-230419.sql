CREATE TABLE IF NOT EXISTS public.type_liasse
(
    id serial NOT NULL,
    libelle character varying(50) COLLATE pg_catalog."default",
    CONSTRAINT pk_type_liasse PRIMARY KEY (id)
)

TABLESPACE pg_default;

insert into public.type_liasse (id, libelle) values (1, 'Document scanné');
insert into public.type_liasse (id, libelle) values (2, 'Document généré');

ALTER TABLE IF EXISTS public.type_liasse
    OWNER to postgres;

ALTER TABLE IF EXISTS public.liasse
    ADD COLUMN type integer;
    
ALTER TABLE IF EXISTS public.liasse
    ADD CONSTRAINT fk_liasse_type_liasse FOREIGN KEY (type)
    REFERENCES public.type_liasse (id) MATCH SIMPLE
    ON UPDATE NO ACTION
    ON DELETE NO ACTION
    NOT VALID;
CREATE INDEX IF NOT EXISTS fki_fk_liasse_type_liasse
    ON public.liasse(type);
    
ALTER TABLE IF EXISTS public.liasse
    ADD COLUMN multi_parcelles boolean DEFAULT False;
    
ALTER TABLE IF EXISTS public.liasse
    ADD COLUMN duree integer;
    
ALTER TABLE IF EXISTS public.parcelle_liasse
    ADD COLUMN date_creation date;
    
ALTER TABLE IF EXISTS public.parcelle_liasse
    ADD COLUMN date_debut date;
    
ALTER TABLE IF EXISTS public.parcelle_liasse
    ADD COLUMN date_fin date;    