update amorce set json_value='{}'::json, json_correction='{}'::json;
update annotation set json_value='{}'::json, json_correction='{}'::json;
update parcelle set json_value='{}'::json, json_correction='{}'::json;
update point_construction set json_value='{}'::json, json_correction='{}'::json;
update voisin set json_value='{}'::json, json_correction='{}'::json;

ALTER TABLE IF EXISTS public.amorce ALTER COLUMN json_value SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.amorce ALTER COLUMN json_correction SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.annotation ALTER COLUMN json_value SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.annotation ALTER COLUMN json_correction SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.parcelle ALTER COLUMN json_value SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.parcelle ALTER COLUMN json_correction SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.point_construction ALTER COLUMN json_value SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.point_construction ALTER COLUMN json_correction SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.voisin ALTER COLUMN json_value SET DEFAULT '{}'::json;
ALTER TABLE IF EXISTS public.voisin ALTER COLUMN json_correction SET DEFAULT '{}'::json;

ALTER TABLE public.amorce ALTER COLUMN geom type geometry(MultiLineString, 29701) USING st_multi(geom);