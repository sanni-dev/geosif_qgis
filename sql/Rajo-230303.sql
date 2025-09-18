DROP TABLE IF EXISTS public.sys_liste_table_fonctionnelle;

ALTER TABLE IF EXISTS public.sys_configuration_table
    ADD COLUMN is_idparcelle_edit boolean DEFAULT False;

ALTER TABLE IF EXISTS public.sys_configuration_table
    ALTER COLUMN json_config SET DEFAULT '[]'::jsonb;

ALTER TABLE IF EXISTS public.sys_configuration_table
    ADD COLUMN is_idparcelle_required boolean DEFAULT False;