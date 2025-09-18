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
path_gpkg = 'D:\\_Projets\\GEOSIF\\qfield'
QField2Pg(path_gpkg).save()
"""
import os, json, shutil
from osgeo import ogr

from project.utils.db import Db
from project.utils.location import Location
from config import Config
import platform


class QField2Pg:
    pkey = "id"
    json_field = "json_value"
    geom_field = "geom"
    feed_file = "retour.txt"
    lot_file = "lot.txt"
    
    def __init__(self, path):
        self.path = path
        self.db = Db()
        self.parcelle_loc = Location("bureau")

    def removePath(self):
        path = self.path
        path = path.replace("/", "\\")
        modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
        shutil.rmtree(modified_path)

    def setCurrentIdLot(self, id_lot):
        self.currentIdLot = id_lot

    def getCurrentIdLot(self):
        return self.currentIdLot

    def save(self, params, fnUpdateProgressBar=None):
        lot_ids = []

        compteur = 1 
        total = len(params["lot"])

        for lot in params["lot"]:
            self.setCurrentIdLot(self.getIdLot(lot['name']))
            id_lot = self.send2db(lot, params["only_insert"])

            if id_lot:
                lot_ids.append(id_lot)
            
            if fnUpdateProgressBar:
                fnUpdateProgressBar(compteur, total)
            
            compteur += 1

        return lot_ids

    def send2db(self, lot, only_insert):
        sys_table = self.getSysTables(lot['name'])

        feedback = self.isFeedBack(lot['name'])

        source = ogr.Open(os.path.join(self.path, lot['name'], 'data.gpkg'), update=False)
        for layer in source:
            for table in sys_table:

                if layer.GetName().find(table) == -1 or (feedback and table == "parcelle") or self.isNotSysLayer(layer):
                    continue

                fields = self.getFieldsFromLayer(layer, table, lot['name'])

                sql = self.getSql(fields, lot['name'], only_insert)

                if sql:
                    self.db.query(sql)

        return self.getCurrentIdLot()

    def isNotSysLayer(self, layer):
        l_defn = layer.GetLayerDefn()
        for field_index in range(l_defn.GetFieldCount()):
            f_defn = l_defn.GetFieldDefn(field_index)
            if f_defn.name == self.json_field:
                return True

        return False

    def getIdLot(self, lot):
        lot_file = os.path.join(self.path, lot, self.lot_file)
        if not os.path.exists(lot_file):
            return None

        id_lot = next(open(lot_file))

        return id_lot.strip()
        
    def getSysTables(self, lot):
        sys_table = []
        for file in os.listdir(os.path.join(self.path, lot)):
            if os.path.isfile(os.path.join(self.path, lot, file)) and file.split('.')[-1] == "json":
                sys_table.append(file.split('.')[0])
                
        return sys_table

    def isFeedBack(self, lot):
        return os.path.exists(os.path.join(self.path, lot, self.feed_file))
        
    def getFieldsFromLayer(self, layer, table, lot):
        c_fields = self.getFieldConfig(table, lot)
        fields = []
        for feature in layer:
            data = {
                "pkey" : self.pkey,
                "data" : [{
                    "target": self.geom_field,
                    "field" : "geometry",
                    "type" : "geometry",
                    "value" : self.geom2pg(feature.GetGeometryRef())
                }]
            }

            for field in c_fields.keys():
                data["data"].append({
                    "target": c_fields[field]['fieldparent'],
                    "field" : c_fields[field]['field'],
                    "type" : c_fields[field]['type'],
                    "value" : feature.GetField(field)
                })
                
                if c_fields[field]['field'] == self.pkey:
                    data["pkey_value"] = feature.GetField(field)
                    data["pkey_type"] = c_fields[field]['type']
                    data["table"] = c_fields[field]['tablesource']
                    
            fields.append(data)
                
        return fields

    def geom2pg(self, geometry):
        if not geometry:
            return "null"

        return "ST_Force2D(ST_GeometryFromText('%s', %s))" % (geometry.ExportToWkt(), Config().getSrid())
            
    def getFieldConfig(self, table, lot):
        with open(os.path.join(self.path, lot, '%s.json' % table)) as json_file:
            data = json.load(json_file)
            
        return data
        
    def getSql(self, data, lot, only_insert):
        sql = ""
        for dt in data:
            table = dt['table']
            f_insert = []
            v_insert = []
            f_update = []
            json_data = {}
            where = self.buildWhere(dt)
            geom_pg = None
            for field in dt['data']:
                # do not include pkey and his value to sql
                if table != "parcelle" and field['target'] == self.pkey:
                    continue

                if field['target'] != self.json_field:
                    value_pg = self.asValuePg(field['value'], field['type'])
                    f_insert.append(field['target'])
                    v_insert.append(value_pg)
                    f_update.append("%s = %s" % (field['target'], value_pg))

                    if field['type'] == "geometry":
                        geom_pg = value_pg
                else:
                    json_data[field['field']] = field['value']

            if len(json_data) > 0:
                f_insert.append(self.json_field)
                v_insert.append(self.asValuePg(json_data, "json"))
                
                json_update = self.getJsonUpdate(json_data)
                f_update.append(json_update)

            if table == "parcelle":
                if not self.isExist(table, dt['pkey_value']): # insert (parcelle, lot_parcelle)
                    id_lot = self.getIdLot(lot)
                    id_parcelle = dt['pkey_value']
                    sql += """
                        insert into %s (%s) values (%s);
                    """ % (table, ",".join(f_insert), ",".join(v_insert))

                    sql += """
                        insert into lot_parcelle (id_lot, id_parcelle) values ('%s', '%s');
                    """ % (id_lot, id_parcelle)

                    self.parcelle_loc.update(id_parcelle)
                elif self.isExist(table, dt['pkey_value']) and not only_insert: # update
                    sql += """
                        update %s set %s where %s;
                    """ % (table, ",".join(f_update), where)

                    self.parcelle_loc.update(dt['pkey_value'])
            else:
                id_exist = self.getIdExist(table, geom_pg)
                if (dt['pkey_value'] or id_exist) and not only_insert: # update
                    if id_exist:
                        where = "id='%s'" % id_exist

                    sql += """
                        update %s set %s where %s;
                    """ % (table, ",".join(f_update), where)
                elif not dt['pkey_value'] and not id_exist: # insert if pk val not exist
                    sql += """
                        insert into %s (%s) values (%s);
                    """ % (table, ",".join(f_insert), ",".join(v_insert))

        return sql

    def isExist(self, table, pkey):
        sql = """
            select count(*) as nb from %s where id='%s'
        """ % (table, pkey)

        return True if self.db.fetchRow(sql)[0] else False

    def getIdExist(self, table, geom_pg):
        if not geom_pg:
            return None

        sql = """
            select pc.id from (
                select p.id, p.geom from %s p, lot l 
                where l.id = '%s' AND st_contains(l.geom, p.geom)
             ) as pc where st_equals(%s, pc.geom)
        """ % (table, self.getCurrentIdLot(), geom_pg)

        res = self.db.fetchRow(sql)

        return res[0] if res else None
            
    def asValuePg(self, value, type):
        if value == None or value == "":
            return "null"
            
        if type == "bool":
            strValue = "false"
            if value == True or str(value).lower()  in ['true', 't', 'oui', 'o']:
                strValue = "true"
        elif type == "integer":
            str(int(value))
        elif type == "real":
            str(float(value))
        elif type == "json":            
            strValue = json.dumps(value).replace("'", "''")
            strValue = "'%s'::json" % strValue
        elif type == "geometry":
            strValue = value
        else:
            strValue = value.replace("'", "''")
            strValue = "'%s'" % strValue
        
        return strValue
        
    def buildWhere(self, data):
        return "%s = %s" % (data['pkey'], self.asValuePg(data['pkey_value'], data['pkey_type']))

    def getJsonUpdate(self, data_json):
        data = []
        for key, val in data_json.items():
            data.append("'%s'" % key)
            data.append(self.asJsonDumps(val))

        f_json = "%s = (%s::jsonb || jsonb_build_object(%s))::json" % (self.json_field, self.json_field, ",".join(data))

        return f_json

    def asJsonDumps(self, str, quote="single"):
        if type(str).__name__ == "str" and quote == "single":
            res = "'%s'" % str.replace("'", "''")
        else:
            res = json.dumps(str)

        return res
