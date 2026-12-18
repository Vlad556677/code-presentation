CREATE TABLE IF NOT EXISTS public."MFO" 
(
	client_id_data integer NOT NULL,
	mfo_id bigint NOT NULL GENERATED ALWAYS AS IDENTITY,
	"Название" text COLLATE pg_catalog."default" NOT NULL,
	"Адрес" text COLLATE pg_catalog."default" NOT NULL,
	collector_id_data integer NOT NULL,
	CONSTRAINT "MFO_pkey" PRIMARY KEY (mfo_id),
	CONSTRAINT "MFO_client_id_data_fkey" FOREIGN KEY (client_id_data)
		REFERENCES public."Client" (client_id) MATCH SIMPLE
		ON UPDATE NO ACTION
		ON DELETE NO ACTION
		NOT VALID,
	CONSTRAINT "MFO_collector_id_data_fkey" FOREIGN KEY (collector_id_data)
		REFERENCES public."Collector" (collector_id) MATCH SIMPLE
		ON UPDATE NO ACTION
		ON DELETE NO ACTION
		NOT VALID
)
TABLESPACE pg_default;

ALTER TABLE IF EXISTS public."MFO"
	OWNER to pistgres;+