# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoSif
                                 A QGIS plugin
 Collecte de données parcellaire
                              -------------------
        begin                : 2023-02-27
        git sha              : $Format:%H$
        copyright            : (C) 2023 by GEOFIT
        email                : geosif@geofit.fr
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""
from project.utils.db import Db
from config import Config

class TableDb:
    type_field = [{
        "label": "Booléen", "value": "bool"
    },{
        "label": "Date", "value": "date"
    },{
        "label": "Entier", "value": "integer"
    },{
        "label": "Liste", "value": "list"
    },{
        "label": "Numérique", "value": "real"
    },{
        "label": "Texte", "value": "text"
    }]

     # {"label": "Photo", "value": "photo"}

    def __init__(self):
        self.db = Db()
        self.config = Config()

        self.srid = self.config.getSrid()

    def getDataTableSys(self):
        sql = """
            SELECT 
                distinct table_name as label, table_name as value
            FROM information_schema.columns 
            WHERE table_schema = 'public' AND column_name IN ('json_value', 'json_correction') 
            AND table_name NOT IN (SELECT sys_tablename FROM sys_configuration_table)
            ORDER BY table_name
        """

        return self.db.selectAsArray(sql)

    def getDataTree(self):
        sql = """
            select
                id as id_table, sys_tablename, 
                jsonb_array_length(json_config) as json_config_dim,
                jsonb_insert(json_config,'{-1}', concat('{
                    "field": "id_parcelle",
                    "alias": "Identifiant parcelle",
                    "type": "text",
                    "default_value": "",
                    "edit": ', is_idparcelle_edit::text ,',
                    "required": ', is_idparcelle_required::text ,'
                }')::jsonb) as json_config
            from sys_configuration_table
            where 1=1
            order by sys_tablename
        """

        return self.db.selectAsArray(sql)

    def getDataList(self, data):
        sql = """
            select
                fl.libelle
            from sys_table_fields_list fl
            inner join sys_table_fields tf on tf.id=fl.id_table_fields
            where tf.table='%s' and tf.field='%s'
            order by fl.libelle
        """ % (data['sys_tablename'], data['child']['field'])

        res = self.db.selectAsArray(sql)
        if res:
            return [r['libelle'] for r in res]
        else:
            return []

    def addTable(self, table):
        # add column id_parcelle to table
        if table != "parcelle":
            sql = """
                ALTER TABLE public.%s  ADD COLUMN IF NOT EXISTS id_parcelle character varying(25);
            """ % table

            self.db.query(sql)

        sql = """
            insert into sys_configuration_table (sys_tablename, is_idparcelle_edit) values ('%s', true);
        """ % table
        self.db.query(sql)

        # CREATE SEQUENCE FOR HISTORY
        sql = """
            CREATE SEQUENCE IF NOT EXISTS historique.sys_id_hist_%s
                INCREMENT 1
                START 1
                MINVALUE 1
                MAXVALUE 9223372036854775807
                CACHE 1;
        """ % table

        # CREATE TABLE FOR HISTORY
        sql = sql + """
            CREATE TABLE IF NOT EXISTS historique.hist_%s
            (
                id character varying(25) COLLATE pg_catalog."default" NOT NULL DEFAULT historique.getkey('hist_%s'::character varying),
                id_object character varying(25) COLLATE pg_catalog."default" NOT NULL,
                user_name character varying(254) COLLATE pg_catalog."default" NOT NULL,
                created_at timestamp with time zone NOT NULL,
                action character varying(254) COLLATE pg_catalog."default" NOT NULL,
                json_value json NOT NULL,
                geom geometry(MultiLineString,%s),
                version integer NOT NULL,
                CONSTRAINT pk_hist_%s PRIMARY KEY (id)
            )
            TABLESPACE pg_default;
        """ % (table, table, self.srid, table)


        return self.db.query(sql)

    def deleteTable(self, data):
        sql = """
            delete from sys_configuration_table where id={0};
            delete from sys_table_fields_list where id_table_fields in (
                select id from sys_table_fields where "table"='{1}'
            );
            delete from sys_table_fields where "table"='{1}';
        """.format(data['id_table'], data['sys_tablename'])

        sql += """
            DROP TABLE IF EXISTS historique.hist_%s;
        """ % data['sys_tablename']

        sql += """
            DROP SEQUENCE IF EXISTS historique.sys_id_hist_%s;
        """ % data['sys_tablename']

        return self.db.query(sql)

    def saveField(self, data_tree, data_form):
        if data_form["mode"] == "add":
            sql = """
                update sys_configuration_table set
                    json_config = jsonb_insert(json_config,'{100}','{
                        "field": "%s",
                        "alias": "%s",
                        "default_value": "%s",
                        "type": "%s",
                        "edit": %s,
                        "required": %s
                      }'::jsonb)
                where id = %s;
            """ % (
                data_form["name"], self.toJsonField(data_form["alias"]), self.toJsonField(data_form["default_value"]),
                data_form["type"], data_form["edit"], data_form["required"], data_tree["id_table"]
            )
        else: # update
            if data_tree["child"]["field"] == "id_parcelle":
                sql = """
                    update sys_configuration_table set is_idparcelle_edit=%s, is_idparcelle_required=%s where id=%s;
                """ % (data_form["edit"], data_form["required"], data_tree["id_table"])
            else:
                json_field = """{
                    "field": "%s",
                    "alias": "%s",
                    "default_value": "%s",
                    "type": "%s",
                    "edit": %s,
                    "required": %s
                }""" % (
                    data_form["name"], self.toJsonField(data_form["alias"]), self.toJsonField(data_form["default_value"]),
                    data_form["type"], data_form["edit"], data_form["required"]
                )

                if data_tree['json_config_dim'] == 1:
                    sql = """
                        update sys_configuration_table set json_config = '[%s]'::jsonb where id=%s;
                    """ % (json_field, data_tree["id_table"])
                else:
                    sql = """
                        UPDATE sys_configuration_table sc
                        SET json_config = jsonb_insert(t.new_properties,'{-1}','%s'::jsonb)
                        FROM (
                            SELECT 
                                c.id, ('['||string_agg(el, ',')||']')::jsonb as new_properties
                            FROM sys_configuration_table c JOIN (
                                SELECT id, jsonb_array_elements_text(json_config) as el FROM sys_configuration_table
                            ) c2 ON c.id=c2.id where el::jsonb->>'field' != '%s'
                            GROUP BY c.id
                        ) t
                        WHERE t.id=sc.id and sc.id=%s;
                    """ % (json_field, data_tree["child"]["field"], data_tree["id_table"])

        if data_form["type"] == "list" and len(data_form["list_values"]) > 0:
            new_id_tf = self.db.getNextSeq("sys_table_fields_id_seq")
            sql += """
                delete from sys_table_fields_list where id_table_fields in (
                    select id from sys_table_fields where "table"='{0}' and field='{1}'
                );
                delete from sys_table_fields where "table"='{0}' and field='{1}';
                insert into sys_table_fields (id, "table", field) values ({2}, '{0}', '{1}');
            """.format(data_tree['sys_tablename'], data_form["name"], new_id_tf)

            for list in data_form["list_values"]:
                sql += """
                    insert into sys_table_fields_list (id_table_fields, libelle) values (%s, %s);
                """ % (new_id_tf, self.db.asString(list))

        return self.db.query(sql)

    def deleteField(self, data):
        # if only one fields reset json_config
        if data['json_config_dim'] == 1:
            sql = """
                update sys_configuration_table set json_config = '[]'::jsonb where id=%s;
            """ % data["id_table"]
        else:
            sql = """
                UPDATE sys_configuration_table sc
                SET json_config = t.new_properties
                FROM (
                    SELECT 
                        c.id, ('['||string_agg(el, ',')||']')::jsonb as new_properties
                    FROM sys_configuration_table c JOIN (
                        SELECT id, jsonb_array_elements_text(json_config) as el FROM sys_configuration_table
                    ) c2 ON c.id=c2.id where el::jsonb->>'field' != '%s'
                    GROUP BY c.id
                ) t
                WHERE t.id=sc.id and sc.id=%s;
            """ % (data["child"]["field"], data["id_table"])

        sql += """
            delete from sys_table_fields_list where id_table_fields in (
                select id from sys_table_fields where "table"='{0}' and field='{1}'
            );
            delete from sys_table_fields where "table"='{0}' and field='{1}';
        """.format(data['sys_tablename'], data["child"]["field"])

        return self.db.query(sql)

    def toJsonField(self, strValue):
        if strValue == None or strValue == "":
            return ""

        try:
            strValue = str(strValue)
        except:
            strValue = str(strValue.encode("utf-8"))

        strValue = strValue.replace("'", "''")
        strValue = strValue.replace('"', '\\"')
        return strValue
    
