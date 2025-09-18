ALTER TABLE IF EXISTS public.point_controle
    ALTER COLUMN id DROP DEFAULT;


DROP SEQUENCE IF EXISTS public.point_controle_id_seq;

CREATE SEQUENCE IF NOT EXISTS public.sys_id_point_controle
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE public.sys_id_point_controle
    OWNER TO postgres;
	
	
ALTER TABLE IF EXISTS public.point_controle
    ALTER COLUMN id SET DEFAULT getkey('point_controle'::character varying);

ALTER TABLE IF EXISTS info_point_controle
    ALTER COLUMN id_point_controle SET NOT NULL,
    ADD CONSTRAINT unique_id_point_controle UNIQUE (id_point_controle);
