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
from config import Config

class DataReader:
    tablename = None
    isCorrection = False
    filter = None
    id_lot = None
    def __init__(self, db):
        self.db = db
        self.schema = "public"
        self.commentaire = {}
        self.conf = Config()

    def setTableName(self, tablename):
        self.tablename = tablename

    def setSchema(self, schema):
        self.schema = schema

    def getIdLot(self):
        return self.id_lot

    def setIdLot(self, id_lot):
        self.id_lot = id_lot

    def getIsCorrection(self):
        return self.isCorrection

    def setIsCorrection(self, isCorrection):
        self.isCorrection = isCorrection

    def setFilter(self, filter):
        self.filter = filter

    def getFieldValueJson(self):
        return "json_value"

    def formattype(self, udt_name):
        if udt_name == "integer":
            return "entier"
        elif udt_name == "boolean":
            return "bool"
        elif udt_name == "numeric":
            return "reel"
        elif udt_name == "geometry":
            return "geometry"
        else:
            return "text"

    def getFieldConfig(self):
        sql = """SELECT column_name, udt_name FROM information_schema.columns 
        WHERE table_schema = '%s' AND table_name = '%s' and udt_name <> 'json' 
        AND column_name <> '%s' """ % (self.schema, self.tablename, self.conf.getGeomCf())

        aResultField = self.db.selectAsArray(sql)
        oConfigField = {}
        if aResultField and len(aResultField) > 0:
            sql = """
                SELECT json_config, is_idparcelle_edit, is_idparcelle_required 
                FROM public.sys_configuration_table WHERE sys_tablename = '%s' 
                limit 1
            """ % self.tablename

            aRes = self.db.selectAsArray(sql)

            if not aRes:
                return oConfigField

            for dataField in aResultField:
                if dataField["column_name"] == "id_parcelle" and not aRes[0]["is_idparcelle_edit"]:
                    continue

                oConfigField[dataField["column_name"]] = {
                    "tablesource": self.tablename,
                    "fieldparent": dataField["column_name"],
                    "field": dataField["column_name"],
                    "type": self.formattype(dataField["udt_name"]),
                    "required": self.determineRequired(dataField["column_name"], aRes, True),
                    "alias": dataField["column_name"]
                }
        else:
            return oConfigField

        if aRes and len(aRes) > 0:
            aFiedsDict = aRes[0]["json_config"]
            for fieldDict in aFiedsDict:
                if not fieldDict["edit"]:
                    continue

                oConfigField[fieldDict["field"]] = {
                    "tablesource": self.tablename,
                    "fieldparent": self.getFieldValueJson(),
                    "field": fieldDict["field"],
                    "type": fieldDict["type"],
                    "required": fieldDict["required"],
                    "alias": fieldDict["alias"],
                    "default_value": self.determineDefaultValue(fieldDict)
                }

        return oConfigField

    def determineDefaultValue(self, fieldDict):
        if not "default_value" in fieldDict.keys():
            return None
        return fieldDict["default_value"]

    def determineRequired(self, field, aRes, default_required):
        if not aRes:
            return default_required

        aFiedsDict = aRes[0]
        if field == "id_parcelle":
            return aFiedsDict["is_idparcelle_required"]
        else:
            return default_required

    def addTableOnField(self, field):
        return "d."+field

    def getFieldsToSelect(self, isCorrection=False):
        fields = self.db.getFieldsFromTable(self.tablename)
        if not fields:
            return False

        aField = []

        for field in fields:
            if field["udt_name"] == "geometry":
                strfield = "ST_AsText({0}) as {1}".format(
                    self.addTableOnField(field["column_name"]), field["column_name"]
                )
                aField.append(strfield)
            else:
                if field["column_name"] == "json_correction":
                    continue
                elif field["column_name"] == "json_value":
                    aField.append(self.addTableOnField(field["column_name"]))
                else:
                    aField.append(self.addTableOnField(field["column_name"]))

        return aField

    def getGeomType(self):
        sql = "SELECT type as typegeom FROM geometry_columns WHERE f_table_name = '%s' LIMIT 1" % self.tablename
        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return "MULTIPOLYGON"

        return res[0]["typegeom"]

    def getDataFicheError(self, id_parcelle):
        sql = """
            SELECT id, validation_status as json FROM public.kobo_form_data WHERE id_parcelle = '%s' 
            and validation_status is not null
        """ % id_parcelle

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False

        fields = []
        values = {}
        for data in res:
            if not type(data["json"]) is dict:
                continue

            self.commentaire[data["id"]] = []
            for key, value in data["json"].items():
                fields.append({
                    key: {
                        "tablesource": "kobo_form_data",
                        "fieldparent": "json",
                        "field": key,
                        "type": self.getTypeOnFiche(data["id"], key),
                        "required": True,
                        "alias": "Age demandeur",
                        "fklink": "id='%s'" % data["id"]
                    }
                })
                values[key] = self.getDataOnFiche(data["id"], key)
                self.commentaire[data["id"]].append(data["json"][key]["comment"])

        return fields, values

    def getTypeOnFiche(self, idfiche, jsonkey):
        sql = """
            SELECT json->>'%s' as val FROM public.kobo_form_data WHERE id = '%s' 
        """ % (jsonkey, idfiche)

        aRes = self.db.selectAsArray(sql)
        if not aRes or len(aRes) == 0:
            return ""
        return aRes[0]["val"]

    def getDataOnFiche(self, idfiche, jsonkey):
        sql = """
            SELECT json->>'%s' as val FROM public.kobo_form_data WHERE id = '%s' 
        """ % (jsonkey, idfiche)

        aRes = self.db.selectAsArray(sql)
        if not aRes or len(aRes) == 0:
            return ""
        return aRes[0]["val"]

    def isIdParcelleExists(self, table):
        sql = """
        SELECT count(column_name) as ct FROM information_schema.columns 
        WHERE table_schema = 'public' AND table_name = '%s' and column_name = 'id_parcelle'
        """ % table

        result = self.db.selectAsArray(sql)
        if result[0]["ct"] == 0:
            return False
        return True

    def buildWhere(self, aParcelles):
        strWhere = "','".join(aParcelles)
        if self.tablename == "parcelle":
            return " WHERE d.id IN ('%s') " % strWhere
        else:
            if self.isIdParcelleExists(self.tablename):
                return " WHERE d.id_parcelle IN ('%s') or  (d.id_parcelle is null and st_intersects(d.geom, l.geom)) " % strWhere
            else:
                return " WHERE st_intersects(d.geom, l.geom) "

    def get(self, aParcelles):
        if self.tablename is None:
            return []

        aField = self.getFieldsToSelect(self.getIsCorrection())
        if not aField:
            return []

        if self.tablename == "parcelle":
            sql = "SELECT %s FROM %s as d " % (",".join(aField), self.tablename)
            sql += self.buildWhere(aParcelles)
        else:
            if self.getIdLot() is None:
                sql = "SELECT %s FROM %s as d , lot as l " % (",".join(aField), self.tablename)
            else:
                sql = """
                    SELECT %s FROM %s as d , (select geom from lot where id = '%s') as l 
                """ % (",".join(aField), self.tablename, self.getIdLot())

            sql += self.buildWhere(aParcelles)

        if self.filter is not None:
            resultFilter = self.applyFilter(self.filter)
            if resultFilter:
                sql += resultFilter

        aRes = self.db.selectAsArray(sql)
        if not aRes or len(aRes) == 0:
            return {
                "tablename" : self.tablename,
                "geomtype" : self.getGeomType(),
                "nameshp" : self.tablename,
                "field_config" : self.getFieldConfig(),
                "data" : []
            }

        aResutl = {
            "tablename" : self.tablename,
            "geomtype" : self.getGeomType(),
            "nameshp" : self.tablename,
            "field_config" : self.getFieldConfig(),
            "data" : []
        }
        for data in aRes:
            aResutl["data"].append(self.readInDetails(data))

        if len(aParcelles) == 1 and self.getIsCorrection():
            aResutl["nameshp"] = aParcelles[0]

        return aResutl

    def applyFilter(self, aFilter):
        if not aFilter or aFilter is None:
            return False

        if self.tablename == "parcelle":
            field = "id"
        else:
            field = "id_parcelle"

        if len(aFilter) == 1:
            query = " = '%s' " % aFilter[0]
        else:
            query = "','".join(aFilter)
            if query is None:
                query = "99999" # no case
            query = " IN ('%s') " % query

        return " WHERE %s %s" % (field, query)

    def readInDetails(self, data):
        obj = {}
        for key in data:
            if isinstance(data[key], dict) and len(data[key].keys()) > 0:
                dictData = data[key]
                for keyint in dictData:
                    obj[keyint] = dictData[keyint]
            else:
                if not key in ["json_value", "json_correction"]:
                    obj[key] = data[key]

        return obj



