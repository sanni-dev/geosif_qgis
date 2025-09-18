CREATE TABLE public.sys_table_fields
(
    id serial NOT NULL,
    "table" character varying(25) NOT NULL,
    field character varying(255) NOT NULL,
    PRIMARY KEY (id)
);

ALTER TABLE IF EXISTS public.sys_table_fields
    OWNER to postgres;
    
    
CREATE TABLE public.sys_table_fields_list
(
    id serial NOT NULL,
    id_table_fields integer NOT NULL,
    libelle character varying(255) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_sys_table_fields_id_sys_table_fields_list FOREIGN KEY (id_table_fields)
        REFERENCES public.sys_table_fields (id) MATCH SIMPLE
        ON UPDATE NO ACTION
        ON DELETE NO ACTION
        NOT VALID
);

ALTER TABLE IF EXISTS public.sys_table_fields_list
    OWNER to postgres;