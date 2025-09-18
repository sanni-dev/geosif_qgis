DROP TABLE IF EXISTS info_point_controle;

DROP SEQUENCE IF EXISTS info_point_controle_id_seq;

ALTER TABLE public.point_controle DROP COLUMN IF EXISTS json_value;
ALTER TABLE public.point_controle DROP COLUMN IF EXISTS json_correction;

ALTER TABLE public.point_controle ADD COLUMN IF NOT EXISTS id_parcelle character varying(25) COLLATE pg_catalog."default";
ALTER TABLE public.point_controle ADD COLUMN IF NOT EXISTS type_erreur character varying COLLATE pg_catalog."default";
ALTER TABLE public.point_controle ADD COLUMN IF NOT EXISTS observation character varying COLLATE pg_catalog."default" NOT NULL;

INSERT INTO public.type_erreur(label_erreur)
	VALUES ('Imprécision');
	
INSERT INTO public.type_erreur(label_erreur)
	VALUES ('Mauvais placement');