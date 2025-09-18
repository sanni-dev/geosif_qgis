
CREATE SCHEMA historique
    AUTHORIZATION postgres;


CREATE SEQUENCE IF NOT EXISTS historique.sys_id_hist_kobo_form_data
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE historique.sys_id_hist_kobo_form_data
    OWNER TO postgres;

CREATE SEQUENCE IF NOT EXISTS historique.sys_id_kobo_doc_attachment
    INCREMENT 1
    START 1
    MINVALUE 1
    MAXVALUE 9223372036854775807
    CACHE 1;

ALTER SEQUENCE historique.sys_id_kobo_doc_attachment
    OWNER TO postgres;


CREATE OR REPLACE FUNCTION historique.getkey(
	var_table_name character varying)
    RETURNS character varying
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
AS $BODY$
DECLARE seqval character varying(25) ;
DECLARE keyident character varying(10) ;
BEGIN

	SELECT nextval('historique.sys_id_'||var_table_name) INTO seqval ; 
	SELECT code INTO keyident FROM sys_code LIMIT 1 ;
	return keyident || seqval;
	
END
$BODY$;

ALTER FUNCTION historique.getkey(character varying)
    OWNER TO postgres;



CREATE TABLE IF NOT EXISTS historique.hist_kobo_form_data
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT historique.getkey('hist_kobo_form_data'::character varying),
    id_object character varying(25) COLLATE pg_catalog."default" NOT NULL,
    user_name character varying(254) COLLATE pg_catalog."default" NOT NULL,
    created_at timestamp with time zone NOT NULL,
    action character varying(254) COLLATE pg_catalog."default" NOT NULL,
    json_value json NOT NULL,
    version integer NOT NULL,
    CONSTRAINT pk_hist_kobo_form_data PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS historique.hist_kobo_form_data
    OWNER to postgres;

CREATE TABLE IF NOT EXISTS historique.hist_kobo_doc_attachment
(
    id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT historique.getkey('kobo_doc_attachment'::character varying),
    id_kobo_form_data character varying(25) COLLATE pg_catalog."default" NOT NULL,
    user_name character varying(254) COLLATE pg_catalog."default" NOT NULL,
    created_at timestamp with time zone NOT NULL,
    action character varying(254) COLLATE pg_catalog."default" NOT NULL,
    media_file character varying(254) COLLATE pg_catalog."default" NOT NULL,
    mimetype character varying(254) COLLATE pg_catalog."default" NOT NULL,
    media_file_basename character varying(254) COLLATE pg_catalog."default" NOT NULL,
    version integer NOT NULL,
    CONSTRAINT pk_hist_kobo_doc_attachment PRIMARY KEY (id)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS historique.hist_kobo_doc_attachment
    OWNER to postgres;