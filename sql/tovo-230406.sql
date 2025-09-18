
ALTER TABLE IF EXISTS public.voisin
    ADD CONSTRAINT voisin_pkey PRIMARY KEY (id);

CREATE OR REPLACE FUNCTION public.get_new_id_lot()
    RETURNS character varying
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
AS $BODY$
DECLARE seqval character varying(25) ;
DECLARE keyident character varying(10) ;
BEGIN

	SELECT nextval('sys_id_lot') INTO seqval ; 
	SELECT code INTO keyident FROM sys_code LIMIT 1 ;
	return keyident || LPAD(seqval, 4, '0');
	
END
$BODY$;