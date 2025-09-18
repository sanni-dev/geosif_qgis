
CREATE INDEX IF NOT EXISTS amorce_geom_gist
    ON public.amorce USING gist
    (geom)
    TABLESPACE pg_default;
	
CREATE INDEX IF NOT EXISTS annotation_geom_gist
    ON public.annotation USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS lot_geom_gist
    ON public.lot USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS parcelle_geom_gist
    ON public.parcelle USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS point_construction_geom_gist
    ON public.point_construction USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS point_controle_geom_gist
    ON public.point_controle USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS voisin_geom_gist
    ON public.voisin USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS zone_exclusion_geom_gist
    ON public.zone_exclusion USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS zone_particuliere_geom_gist
    ON public.zone_particuliere USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS ligne_particuliere_geom_gist
    ON public.ligne_particuliere USING gist
    (geom)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS ligne_exclusion_geom_gist
    ON public.ligne_exclusion USING gist
    (geom)
    TABLESPACE pg_default;
	
	
CREATE INDEX IF NOT EXISTS lot_parcelle_id_parcelle_idx
    ON public.lot_parcelle USING btree
    (id_parcelle)
    TABLESPACE pg_default;
	
	
	CREATE INDEX IF NOT EXISTS lot_parcelle_id_lot_idx
    ON public.lot_parcelle USING btree
    (id_lot)
    TABLESPACE pg_default;
    
CREATE INDEX IF NOT EXISTS amorce_id_idx
    ON public.amorce USING btree
    (id)
    TABLESPACE pg_default;
	
CREATE INDEX IF NOT EXISTS annotation_id_idx
    ON public.annotation USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS ligne_exclusion_id_idx
    ON public.ligne_exclusion USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS ligne_particuliere_id_idx
    ON public.ligne_particuliere USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS parcelle_id_idx
    ON public.parcelle USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS point_construction_id_idx
    ON public.point_construction USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS point_controle_id_idx
    ON public.point_controle USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS voisin_id_idx
    ON public.voisin USING btree
    (id)
    TABLESPACE pg_default;
	
	CREATE INDEX IF NOT EXISTS zone_exclusion_id_idx
    ON public.zone_exclusion USING btree
    (id)
    TABLESPACE pg_default;
	
	
	CREATE INDEX IF NOT EXISTS zone_particuliere_id_idx
    ON public.zone_particuliere USING btree
    (id)
    TABLESPACE pg_default;
	
	