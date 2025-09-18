CREATE TABLE public.type_etat
(
    id bigserial NOT NULL,
    libelle character varying(25),
    description character varying(255),
    PRIMARY KEY (id)
);

ALTER TABLE IF EXISTS public.type_etat
    OWNER to postgres;
    
insert into type_etat (id, libelle, description) values (1, 'OK', 'Parcelle complétée et contrôlée par les opérateurs'),
                                                        (2, 'ERREUR', 'Parcelle présentant des anomalies selon l''opérateur et nécessitant un potentiel retour sur le terrain'),
                                                        (3, 'CQI', 'Parcelle contrôlée par le superviseur'),
                                                        (4, 'CQE en cours', 'Parcelle soumise en CQE'),
                                                        (5, 'CQE OK', 'Parcelle validée en CQE'),
                                                        (6, 'CQE NOK', 'Parcelle rejetée en CQE'),
                                                        (7, 'CERTIFIE', 'Parcelle et dossier édités en CF');

CREATE TABLE public.parcelle_controle
(
    id_parcelle character varying(25) NOT NULL,
    id_type_etat integer,
    controle boolean DEFAULT true,
    observation character varying(255),
    PRIMARY KEY (id_parcelle),
    CONSTRAINT fk_parcelle_controle_type_etat FOREIGN KEY (id_type_etat)
        REFERENCES public.type_etat (id) MATCH SIMPLE
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
        NOT VALID
);

ALTER TABLE IF EXISTS public.parcelle_controle
    OWNER to postgres;
    
ALTER TABLE IF EXISTS public.entite_admin
    ADD COLUMN geom geometry(MultiPolygon,32738);
	
CREATE INDEX IF NOT EXISTS sidx_entite_admin_geom
    ON public.entite_admin USING gist
    (geom)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS kobo_form_data_json_region_parcelle
    ON public.kobo_form_data USING btree
    ((json ->> 'description_du_terrain/region_parcelle'::text) COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS kobo_form_data_json_district_parcelle
    ON public.kobo_form_data USING btree
    ((json ->> 'description_du_terrain/district_parcelle'::text) COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS kobo_form_data_json_commune_parcelle
    ON public.kobo_form_data USING btree
    ((json ->> 'description_du_terrain/commune_parcelle'::text) COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS kobo_form_data_json_fokontany_parcelle
    ON public.kobo_form_data USING btree
    ((json ->> 'description_du_terrain/fokontany_parcelle'::text) COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS kobo_form_data_json_hameau_parcelle
    ON public.kobo_form_data USING btree
    ((json ->> 'description_du_terrain/hameau_parcelle'::text) COLLATE pg_catalog."default" ASC NULLS LAST)
    TABLESPACE pg_default;
    
CREATE TABLE historique.hist_parcelle_geom
(
    id bigserial NOT NULL,
    id_parcelle character varying(25) NOT NULL,
    created_at timestamp with time zone,
    version integer,
    geom geometry(MultiPolygon,32738),
    PRIMARY KEY (id)
);

ALTER TABLE IF EXISTS historique.hist_parcelle_geom
    OWNER to postgres;
    
CREATE TABLE historique.hist_parcelle_etat
(
    id bigserial NOT NULL,
    id_parcelle character varying(25) NOT NULL,
    created_at timestamp with time zone,
    version integer,
    id_type_etat integer,
    observation character varying(255),
    PRIMARY KEY (id)
);

ALTER TABLE IF EXISTS historique.hist_parcelle_etat
    OWNER to postgres;
    
CREATE OR REPLACE FUNCTION public.on_update_parcelle_geom()
    RETURNS trigger
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE NOT LEAKPROOF
AS $BODY$
BEGIN
    IF NOT ST_Equals(OLD.geom, NEW.geom) THEN
        INSERT INTO historique.hist_parcelle_geom (id_parcelle, created_at, version, geom)
		(SELECT OLD.id, NOW(), COUNT(id)+1, OLD.geom FROM historique.hist_parcelle_geom WHERE id_parcelle=OLD.id);
    END IF;

    RETURN NEW;
END;
$BODY$;

ALTER FUNCTION public.on_update_parcelle_geom()
    OWNER TO postgres;
    
CREATE TRIGGER after_update_trigger
    AFTER UPDATE 
    ON public.parcelle
    FOR EACH ROW
    EXECUTE FUNCTION public.on_update_parcelle_geom();
    
CREATE OR REPLACE FUNCTION public.on_update_parcelle_controle()
    RETURNS trigger
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE NOT LEAKPROOF
AS $BODY$
BEGIN
    IF OLD.id_type_etat <> NEW.id_type_etat THEN
        INSERT INTO historique.hist_parcelle_etat (id_parcelle, created_at, version, id_type_etat, observation)
		(SELECT OLD.id_parcelle, NOW(), COUNT(id_parcelle)+1, OLD.id_type_etat, OLD.observation FROM historique.hist_parcelle_etat WHERE id_parcelle=OLD.id_parcelle);
    END IF;

    RETURN NEW;
END;
$BODY$;

ALTER FUNCTION public.on_update_parcelle_controle()
    OWNER TO postgres;
    
CREATE TRIGGER after_update_trigger
    AFTER UPDATE 
    ON public.parcelle_controle
    FOR EACH ROW
    EXECUTE FUNCTION public.on_update_parcelle_controle();
    
ALTER TABLE IF EXISTS public.point_controle
    ALTER COLUMN observation DROP NOT NULL;