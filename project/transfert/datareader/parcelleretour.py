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
import os.path

from .datareader import DataReader
from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter

class ParcelleRetour(DataReader):
    def __init__(self, db):
        super().__init__(db)
        self.setTableName("parcelle")
        self.log = LogWriter("C:/tmp/geosif-v2")
        self.timetask = Timetask()

    def get(self, aParcelles):
        if len(aParcelles) == 0:
            return []

        self.aParcelles = aParcelles

        aField = self.getFieldsToSelect()

        if not aField:
            return []

        sql = "SELECT %s FROM %s as d " % (",".join(aField), self.tablename)
        sql += """
            , (select geom from lot where id = '%s') as prm 
                where st_intersects(d.geom, st_buffer(prm.geom, 10)) 
        """ % self.getIdLot()

        self.log.write("\n %s \n" % sql)

        aRes = self.db.selectAsArray(sql)
        if not aRes or len(aRes) == 0:
            return {
                "tablename" : self.tablename,
                "geomtype" : self.getGeomType(),
                "nameshp" : "parcelle_reference",
                "field_config" : self.getFieldConfig(),
                "data" : []
            }

        aResutl = {
            "tablename" : self.tablename,
            "geomtype" : self.getGeomType(),
            "nameshp" : "parcelle_reference",
            "field_config" : self.getFieldConfig(),
            "data" : []
        }
        for data in aRes:
            aResutl["data"].append(self.readInDetails(data))
        return aResutl

    def getFieldsToSelect(self):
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
                else:
                    aField.append(self.addTableOnField(field["column_name"]))
        return aField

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

        obj["f_globale"] = self.generateErrorGlobale(data["id"])
        obj["f_error"] = self.generateError(data["id"])
        return obj

    def generateImageGlobale(self, id_parcelle):
        return "F_GLOBALE/%s.png" % id_parcelle

    def generateErrorGlobale(self, id_parcelle):
        if not id_parcelle in self.aParcelles:
            return None

        filename = self.generateImageGlobale(id_parcelle)
        return filename

    def generateError(self, id_parcelle):
        if not id_parcelle in self.aParcelles:
            return None

        filename = self.generateImageError(id_parcelle)
        return filename

    def generateImageError(self, id_parcelle):
        return "F_ERREUR/%s.png" % id_parcelle


    def getFieldConfig(self):
        sql = """SELECT column_name, udt_name FROM information_schema.columns 
        WHERE table_schema = '%s' 
        AND table_name = '%s' and udt_name <> 'json' AND column_name <> '%s' 
        """ % (self.schema, self.tablename, self.conf.getGeomCf())

        aRes = self.db.selectAsArray(sql)
        oConfigField = {}
        if aRes and len(aRes) > 0:
            for dataField in aRes:
                oConfigField[dataField["column_name"]] = {
                    "tablesource": self.tablename,
                    "fieldparent": dataField["column_name"],
                    "field": dataField["column_name"],
                    "type": self.formattype(dataField["udt_name"]),
                    "required": True,
                    "alias": dataField["column_name"]
                }

        sql = """
            SELECT json_config FROM public.sys_configuration_table WHERE sys_tablename = '%s' limit 1
        """ % self.tablename

        aRes = self.db.selectAsArray(sql)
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
                    "alias": fieldDict["alias"]
                }

        oConfigField["f_globale"] = {
            "tablesource": None,
            "fieldparent": None,
            "field": "f_globale",
            "type": "photo",
            "required": False,
            "alias": "Erreur globale"
        }

        oConfigField["f_error"] = {
            "tablesource": None,
            "fieldparent": None,
            "field": "f_error",
            "type": "photo",
            "required": False,
            "alias": "Erreur de la parcelle"
        }

        return oConfigField

