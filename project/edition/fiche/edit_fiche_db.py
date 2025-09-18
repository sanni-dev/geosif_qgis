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
import json
import os.path

import requests
from project.utils.db import Db
from config import Config
from datetime import datetime


class EditFicheDb:
    srv_upload = "liasse/upload"
    type_generate_id = 2
    file_generate = "repository/doc_generated.pdf"

    def __init__(self):
        self.db = Db()

    def getDataTableSys(self):
        sql = """
            select 
                distinct sys_tablename
            from sys_configuration_table
            order by sys_tablename
        """

        return self.db.selectAsArray(sql)

    def isFunctional(self, table):
        table = table.split(".")[-1]

        sql = "select count(id) as nb from sys_configuration_table where sys_tablename='%s'" % table

        return True if self.db.fetchRow(sql)[0] > 0 else False

    def getSheetForm(self, table):
        if table == "parcelle":
            edit = "false::text"
            required = "false::text"
        else:
            edit = "is_idparcelle_edit::text"
            required = "is_idparcelle_required::text"

        sql = """
            select
                id as id_table, sys_tablename, 
                jsonb_array_length(json_config) as json_config_dim,
                jsonb_insert(json_config,'{-1}', concat('{
                    "field": "id_parcelle",
                    "alias": "Identifiant parcelle",
                    "type": "text",
                    "edit": ', %s ,',
                    "required": ', %s ,'
                }')::jsonb) as json_config
            from sys_configuration_table
            where sys_tablename='%s'
        """ % (edit, required, table)

        res = self.db.selectAsArray(sql)
        if len(res) == 0:
            return None

        data_form = res[0]
        for dt in data_form['json_config']:
            dt['list_value'] = self.getListValue(data_form['sys_tablename'], dt['field'])

        return data_form

    def getListValue(self, table, field):
        sql = """
            select
                fl.libelle as value, fl.libelle
            from sys_table_fields_list fl
            inner join sys_table_fields tf on tf.id=fl.id_table_fields
            where tf.table='%s' and tf.field='%s'
            order by fl.libelle
        """ % (table, field)

        return self.db.selectAsArray(sql)

    def getSheetData(self, table, id_object):
        if table == 'parcelle':
            fields = "id as id_parcelle, json_value"
        elif table in ['ligne_particuliere', 'zone_particuliere']:
            fields = "null as id_parcelle, json_value"
        else:
            fields = "id_parcelle, json_value"

        sql = """
            select %s from %s where id='%s'
        """ % (fields, table, id_object)

        res = self.db.selectAsArray(sql)

        data = None
        if len(res) > 0:
            data = res[0]["json_value"] if type(res[0]["json_value"]).__name__ == 'dict' else {}
            data["id_obj"] = id_object
            data["sys_table"] = table
            data["id_parcelle"] = res[0]["id_parcelle"]

        return data

    def getLiasseConfig(self):
        sql = """
            select 
                id, code, description, require, type, multi_parcelles, duree
            from liasse 
            order by code asc
        """

        return self.db.selectAsArray(sql)

    def getLiasseData(self, table, id_object):
        if table != "parcelle":
            return []

        sql = """
            select 
                id_liasse, file_basename, 
                to_char(date_debut, 'dd/mm/yyyy') as date_debut, to_char(date_fin, 'dd/mm/yyyy') as date_fin,
                statut
            from parcelle_liasse 
            where id_parcelle='%s'
        """ % id_object

        return self.db.selectAsArray(sql)
    
    def getLiasseStatut(self):
        sql = """
            select 
                id, type
            from statut_liasse
        """

        return self.db.selectAsArray(sql)

    def saveFiche(self, data, data_liasse):
        fields = ""
        if "id_parcelle" in data.keys():
            fields += "id_parcelle='%s', " % data["id_parcelle"]
        fields += "json_value = '%s'" % json.dumps(data['json_value']).replace("'", "''")

        sql = """
            update %s set %s where id='%s'
        """ % (data['table'], fields, data['id_obj'])

        res_fiche = self.db.query(sql)

        # save history
        res_history = self.saveHistory(data)

        res_liasse = self.uploadFile(data_liasse, data['user_name'])

        print(res_fiche , res_liasse , res_history)

        return (res_fiche and res_liasse and res_history)

    def uploadFile(self, data_liasse, user_name):
        backend_url = self.getBackendUrl()
        if len(data_liasse) > 0:
            for liasse in data_liasse['data']:
                params = {
                    'id_parcelle': data_liasse['id_obj'],
                    'id_liasse': liasse['id_liasse'],
                    'date_debut': liasse['date_debut'],
                    'date_fin': liasse['date_fin'],
                    'multi_parcelles': liasse['multi_parcelles'],
                    'statut': liasse['statut'],
                    'user_name': user_name
                }

                if liasse['type_liasse'] == self.type_generate_id:
                    path_file = os.path.join(os.path.dirname(__file__), '..', self.file_generate)
                else:
                    path_file = liasse['path_file']

                if os.path.exists(path_file):
                    file = {'fichier': open(path_file, 'rb')}
                    response = requests.post(backend_url, files=file, data=params)
                else:
                    response = requests.post(backend_url, data=params)

                if response.status_code != 200:
                    return False

        return True

    def getBackendUrl(self):
        url_be = Config().getBackendUrl()
        url = url_be if url_be.endswith("/") else "%s/" % url_be
        return "%s%s" % (url, self.srv_upload)
    

    def saveHistory(self, data):
        # version = self.getVersion(data)[0]['count']
        version = self.getVersion(data)
        data['json_value'] = self.castJson(data['json_value'])

        sql = """
            INSERT INTO historique.hist_%s (id_object, user_name, created_at, action, json_value, version)
            VALUES ('%s', '%s', '%s', '%s', '%s', '%s');
        """ % (data['table'], data['id_obj'], data['user_name'], datetime.now(), data['action'], data['json_value'], version+1)

        return self.db.query(sql)
    
    def getVersion(self, data):
        sql = """
            SELECT COUNT(id_object) FROM historique.hist_%s
            WHERE id_object = '%s' AND action =  '%s'
        """ % (data['table'], data['id_obj'], data['action'])

        oDb = Db()
        resultList = oDb.selectAsArray(sql)

        if not resultList or len(resultList) == 0:
            return 0

        return resultList[0]["count"]

    
    def castJson(self, data_json):
        return json.dumps(data_json).replace("'", "''")
