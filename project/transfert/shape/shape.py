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
import os

from qgis.core import (QgsApplication, QgsFields, QgsField,
                       QgsVectorFileWriter, QgsWkbTypes, QgsCoordinateReferenceSystem,
                       QgsVectorLayer, QgsFeature, QgsGeometry, QgsPointXY, QgsFieldConstraints, QgsProject)

from qgis.PyQt.QtCore import QVariant
from config import Config

class Shape:
    layername = None
    debug = False
    retour = False
    def __init__(self):
        self.afieldattributes = []
        self.config = Config()

    def setLayerName(self, layername):
        self.layername = layername

    def getLayerName(self):
        return self.layername

    def setDebug(self, debug):
        self.debug = debug

    def getDebug(self):
        return self.debug

    def setRetour(self, retour):
        self.retour = retour

    def getRetour(self):
        return self.retour

    def isRetour(self):
        return self.getRetour()

    def setTableName(self, table):
        self.tablename = table

    def setDatasource(self, datasource):
        self.datasource = datasource

    def setJsonConfigForSaving(self, jsonconfigforsaving):
        self.jsonconfigforsaving = jsonconfigforsaving

    def setFieldsAttributes(self, afieldattributes):
        self.afieldattributes = afieldattributes

    def getFieldsAttributes(self):
        return self.afieldattributes

    def setTmpRepository(self, tmprepository):
        self.tmprepository = tmprepository

    def getTmpRepository(self):
        return self.tmprepository

    def setDataLayer(self, datalayer):
        self.datalayer = datalayer
        if "tablename" in self.datalayer.keys():
            self.setTableName(self.datalayer["tablename"])

    def setGeomField(self, geom):
        self.geom = geom

    def getGeomField(self):
        return self.geom

    def setJsonLayer(self, jsonlayer):
        self.jsonlayer = jsonlayer

    def getJsonLayer(self):
        return self.jsonlayer

    def getDataJsonLayer(self):
        data = self.datalayer["data"]
        return data

    def buildJsonLayer(self):
        dataDict = self.datalayer["field_config"]
        aFields = {}
        aFieldsAsAttributes = []
        for keyfield in dataDict:
            aFields[keyfield] = dataDict[keyfield]
            #aFields.append(dataDict[keyfield])
            if dataDict[keyfield]["type"] != "geometry":
                aFieldsAsAttributes.append(dataDict[keyfield]["field"])
            else:
                self.setGeomField(dataDict[keyfield]["field"])

        self.setFieldsAttributes(aFieldsAsAttributes)

        return aFields

    def getTypeField(self, strtype):
        if strtype == "text":
            return QVariant.String
        elif strtype == "integer":
            return QVariant.Int
        else:
            return QVariant.String

    def formatField(self, fieldConfig, strtype):
        namefield = fieldConfig["nameshp"]
        if strtype == "text":
            oQgsField = QgsField(namefield, QVariant.String, '', 255)
        elif strtype == "integer":
            oQgsField = QgsField(namefield, QVariant.Int, '', 10, 0)
        elif strtype == "bool":
            oQgsField = QgsField(namefield, QVariant.String, '', 255)
        elif strtype == "real":
            oQgsField = QgsField(namefield, QVariant.Double, '', 10, 2)
        elif strtype == "date":
            oQgsField = QgsField(namefield, QVariant.Date, '', 80)
        else:
            oQgsField = QgsField(namefield, QVariant.String, '', 255)

        if fieldConfig["required"]:
            oConstraint = QgsFieldConstraints()
            oConstraint.setConstraint(QgsFieldConstraints.ConstraintNotNull)
            oQgsField.setConstraints(oConstraint)
            #print("add constraint %s non null %s " % (fieldConfig["field"], fieldConfig["required"]))

        return oQgsField

    def getTypeGeom(self, strtype):
        strtype = strtype.upper()
        if strtype == "LINESTRING":
            return "LineString"
        elif strtype == "MULTILINESTRING":
            return "MultiLineString"
        elif strtype == "MULTIPOLYGON":
            return "MultiPolygon"
        elif strtype == "POLYGON":
            return "Polygon"
        elif strtype == "POINT":
            return "Point"
        else:
            return "MultiPolygon"


    def getNameField(self, compteur):
        return str("f%s" % compteur)

    def getSrid(self):
        return self.config.getSrid()

    def buildLayer(self):
        jsonConfigForSaving = {}
        fields = QgsFields()
        jsonField = self.buildJsonLayer()

        # if self.getDebug():
        #     print("fields on create")
        #     print(jsonField)

        self.setJsonLayer(jsonField)
        compteur = 1

        if self.getDebug():
            print("config json before boucle")
            print(jsonConfigForSaving)

        for fieldname in jsonField:
            field = jsonField[fieldname]
            if field["type"] == "geometry":
                continue

            fieldTraiment = field
            fieldTraiment["nameshp"] = self.getNameField(compteur)

            oQgsField = self.formatField(fieldTraiment, field["type"])
            fields.append(oQgsField)

            if not fieldTraiment["tablesource"] is None or self.isRetour():
                jsonConfigForSaving[fieldTraiment["nameshp"]] = fieldTraiment
                compteur +=1


        configLayer = "%s?crs=EPSG:%s" % (self.getTypeGeom(self.datalayer["geomtype"]), self.getSrid())

        layer = QgsVectorLayer(configLayer, self.tablename+"-export", "memory")
        layer.dataProvider().addAttributes(fields)
        layer.updateFields()

        # if self.getDebug():
        #     print("config json")
        #     print(jsonConfigForSaving)

        self.setJsonConfigForSaving(jsonConfigForSaving)
        return layer, fields

    def getFinalyLayerName(self):
        if not self.getLayerName() is None:
            return self.getLayerName()
        return self.tablename

    def saveLayerAsShapeV3(self, layer):
        name = "%s.shp" % self.getFinalyLayerName()
        path = os.path.join(self.getTmpRepository(), name)

        self.setDatasource(path)
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "ESRI Shapefile"
        options.includeZ = False
        options.fileEncoding = "UTF8"
        options.layerName = self.getFinalyLayerName()
        options.actionOnExistingFile = QgsVectorFileWriter.CreateOrOverwriteLayer

        QgsVectorFileWriter.writeAsVectorFormatV3(
            layer,
            self.datasource,
            QgsProject.instance().transformContext(),
            options
        )

        layer = QgsVectorLayer(path, self.getFinalyLayerName(), "ogr")
        return layer


    def saveLayerAsShape(self, layer):
        name = "%s.shp" % self.getFinalyLayerName()
        path = os.path.join(self.getTmpRepository(), name)

        self.setDatasource(path)
        try:
            QgsVectorFileWriter.writeAsVectorFormat(
                layer,
                self.datasource,
                "UTF8",
                QgsCoordinateReferenceSystem('EPSG:%s' % self.getSrid()),
                "ESRI Shapefile"
            )
        except:
            print("WARN : erreur on creation %s" % path)

        layer = QgsVectorLayer(path, self.getFinalyLayerName(), "ogr")
        return layer

    def addAttributes(self, feat, data):
        jsonField = self.getJsonLayer()
        for fieldkey in data:
            if not fieldkey in self.getFieldsAttributes():
                continue
            if fieldkey not in jsonField:
                value = str(data[fieldkey])
            else:
                if jsonField[fieldkey]["type"] == "integer":
                    value = None if data[fieldkey] is None else int(data[fieldkey])
                elif jsonField[fieldkey]["type"] == "bool":
                    value = 'True' if data[fieldkey] == True else 'False'
                elif jsonField[fieldkey]["type"] == "real":
                    value = None if data[fieldkey] is None else float(data[fieldkey])
                else:
                    value = None if data[fieldkey] is None else str(data[fieldkey])

            feat[jsonField[fieldkey]["nameshp"]] = value
        return feat


    def addData(self, layer, fields):
        if len(self.getDataJsonLayer()) == 0:
            return True

        for data in self.getDataJsonLayer():
            try:
                feat = QgsFeature(fields)
                feat = self.addAttributes(feat, data)
                feat = self.addGeometry(feat, data)
                layer.dataProvider().addFeatures([feat])
            except Exception as e:
                return False

    def addGeometry(self, feat, data):
        geomValue = data[self.getGeomField()]
        if geomValue is None:
            return feat

        feat.setGeometry(QgsGeometry.fromWkt(geomValue))
        return feat

    def create(self):
        layer, fields = self.buildLayer()
        self.addData(layer, fields)
        layerSaved = self.saveLayerAsShape(layer)
        self.saveconfigJson()
        return layerSaved

    def saveconfigJson(self):
        name = "%s.json" % self.getFinalyLayerName()
        path = os.path.join(self.getTmpRepository(), name)
        json_object = json.dumps(self.jsonconfigforsaving, indent=4)

        # Writing to sample.json
        with open(path, "w") as outfile:
            outfile.write(json_object)


