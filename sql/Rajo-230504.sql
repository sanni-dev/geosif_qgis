DROP FUNCTION IF EXISTS public.get_new_id_lot();

CREATE OR REPLACE FUNCTION public.get_new_id_lot(
	)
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
	return keyident || LPAD(seqval, 4, '0') || 'B';
	
END
$BODY$;

DROP FUNCTION IF EXISTS public.get_new_id_lot(varchar(10));

CREATE OR REPLACE FUNCTION public.get_new_id_lot(
	code_bureau varchar(10))
    RETURNS character varying
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE PARALLEL UNSAFE
AS $BODY$
DECLARE seqval character varying(25) ;
DECLARE keyident character varying(10) ;
BEGIN

	SELECT nextval('sys_id_lot') INTO seqval ; 
	return code_bureau || LPAD(seqval, 4, '0');
	
END
$BODY$;

ALTER FUNCTION public.get_new_id_lot()
    OWNER TO postgres;
