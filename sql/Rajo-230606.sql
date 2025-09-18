ALTER TABLE IF EXISTS public.amorce ALTER COLUMN id_parcelle DROP NOT NULL;
ALTER TABLE IF EXISTS public.annotation ALTER COLUMN id_parcelle DROP NOT NULL;
ALTER TABLE IF EXISTS public.point_construction ALTER COLUMN id_parcelle DROP NOT NULL;