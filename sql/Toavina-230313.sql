ALTER TABLE IF EXISTS public.user_groupe
    ADD CONSTRAINT fk_groupe_id_to_user FOREIGN KEY (user_id)
    REFERENCES public.users_user (id) MATCH SIMPLE
    ON UPDATE CASCADE
    ON DELETE CASCADE;