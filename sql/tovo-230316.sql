CREATE EXTENSION IF NOT EXISTS unaccent
    SCHEMA public
    VERSION "1.1";

ALTER TABLE annotation
ADD CONSTRAINT annotation_pkey PRIMARY KEY (id) ;