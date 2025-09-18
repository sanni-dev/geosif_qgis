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
import re
import xml.etree.ElementTree as ET

class JsonToXml:
    def __init__(self, jsondata):
        self.jsondata = jsondata

    def translate(self):
        data = self.jsondata
        self.writeXml(data)

    def getKpiAssetUid(self):
        return self.kpiuuid


    def setKpiAssetUid(self, kpiuuid):
        self.kpiuuid = kpiuuid

    def getUuid(self):
        return self.uuid

    def setUuid(self, uuid):
        self.uuid = uuid

    def getVersion(self):
        return self.version

    def setVersion(self, version):
        self.version = version

    def setDestinationFile(self, xmlPath):
        self.xmlPathDestination = xmlPath

    def getDestinationFile(self):
        return self.xmlPathDestination

    def manageEltInArray(self, node, aData, keyJsonParent):
        for keyJson in aData:
            if type(aData[keyJson]).__name__ == "list":
                pass
            else:
                keyJsonCurent = keyJson.replace(keyJsonParent+"/", "")
                self.createDom(keyJsonCurent, node, aData[keyJson])

    def buildNodes(self, jsonKey, dom, number):
        aNodes = jsonKey.split("/")

        curentNode = ET.SubElement(dom, aNodes[0])
        aNodesCreated = []
        for i in range(number):
            node = ET.SubElement(curentNode, aNodes[1])
            aNodesCreated.append(node)

        return aNodesCreated

    def writeXml(self, data):
        root = ET.Element(self.getKpiAssetUid())
        root.set("ID", self.getKpiAssetUid())
        root.set("version", self.getVersion())
        root.set("xmlns:ev", "http://www.w3.org/2001/xml-events")
        root.set("xmlns:orx", "http://openrosa.org/xforms")
        root.set("xmlns:odk", "http://www.opendatakit.org/xforms")
        root.set("xmlns:h", "http://www.w3.org/1999/xhtml")
        root.set("xmlns:jr", "http://openrosa.org/javarosa")
        root.set("xmlns:xsd", "http://www.w3.org/2001/XMLSchema")

        self.data = data

        for keyJson in data:
            if type(data[keyJson]).__name__ == "list":
                listData = data[keyJson]
                if keyJson == "_geolocation":
                    self.createDom("_geolocation", root, self.formatLocation(listData))
                else:
                    aNodeArray = self.buildNodes(keyJson, root, len(listData))
                    for i in range(len(listData)):
                        self.manageEltInArray(aNodeArray[i], listData[i], keyJson)
            else:
                self.createDom(keyJson, root, self.data[keyJson])

        if (not self.isExist(root, "formhub")):
            root = self.createFormHub(root)

        tree = ET.ElementTree(root)
        tree.write(self.getDestinationFile(), encoding='utf-8', xml_declaration=True)
        # import shutil
        # shutil.copyfile(self.getDestinationFile(), "d:/tmp/andrana.xml")

    def formatLocation(self, data):
        strData = ""
        for i in range(len(data)):
            if strData != "":
                strData += " "
            strData += str(data[i])
        return strData

    def createFormHub(self, node):
        curentNode = ET.SubElement(node, "formhub")
        curentNode = ET.SubElement(curentNode, "uuid")
        curentNode.text = str(self.getUuid())
        return node

    def isExist(self, curentNode, node):
        return curentNode.find(node) is not None

    def createDom(self, jsonKeyStr, domParent, value, insertValue=True):
        if str(value) == "":
            return False

        aNodes = jsonKeyStr.split("/")
        curentNode = domParent
        for node in aNodes:
            if(not self.isExist(curentNode, node)):
                curentNode = ET.SubElement(curentNode, node)
            else:
                curentNode = curentNode.find(node)

        if insertValue:
            try:
                curentNode.text = self.formatValue(str(value))
            except:
                pass
        return curentNode

    def formatValue(self, value):
        return value
