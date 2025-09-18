# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2023-02-10
        git sha              : $Format:%H$
        copyright            : (C) 2019 by GEOFIT MADA
        email                : info@z-it.com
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
from qgis.core import QgsProject, QgsMapLayer
import xml.etree.ElementTree as ET
import os
import json
from config import Config

class ParamsFormEdit :
    bRemoteError = True
    def __init__(self, db):
        self.db = db
        self.conf = Config()
        self.tableConfig = self.getTableConfig()

    def setIdLayerParcelleDigit(self, idlayer):
        self.idlayerdigit = idlayer

    def getIdLayerParcelleDigit(self):
        return self.idlayerdigit

    def getTableConfig(self):
        sql ="""
        select sys_tablename from public.sys_configuration_table
        """
        ares = self.db.selectAsArray(sql)
        adata = []
        for data in ares:
            adata.append(data["sys_tablename"])
        return adata

    def log(self, data):
        if(self.bRemoteError):
            print(data)

    def setIdlot(self, idlot):
        self.idlot = idlot

    def getIdlot(self):
        return self.idlot

    def setFolder(self, folder):
        self.folder = folder

    def getExtentData(self):
        sql = """
            SELECT 
                st_astext(ST_GeometryN(st_buffer(geom, 100), 1)) as extent
            FROM lot 
            WHERE id = '%s'
        """ % self.getIdlot()

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        return result[0]["extent"]


    def setPathQfieldProject(self, pathqfield):
        self.pathqfield = pathqfield

    def getPathQfieldProject(self):
        return self.pathqfield

    def getProjectFileQfield(self):
        for f in os.listdir(self.folder):
            path = os.path.join(self.folder, f)
            if os.path.isfile(path):
                root, extension = os.path.splitext(path)
                if extension == '.qgs':
                    self.setPathQfieldProject(path)
                    return path
        return False

    def writeConfigGlobaleQfield(self, fileprj):
        return True
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeQfieldSync = root.findall('properties')[0].findall('qfieldsync')
        if len(aNodeQfieldSync) == 0:
            return False

        nodearea = aNodeQfieldSync[0].find('areaOfInterest')
        nodecrs = aNodeQfieldSync[0].find('areaOfInterestCrs')
        if nodearea is None:
            strArea = """
            <areaOfInterest type="QString">%s</areaOfInterest>
            
            """ % self.getExtentData()
            root = ET.fromstring(strArea)
            aNodeQfieldSync[0].insert(0, root)
        else:
            nodearea.text = self.getExtentData()


        if nodecrs is None:
            strArea = """
            <areaOfInterestCrs type="QString">%s</areaOfInterestCrs>
            
            """ % self.conf.getCrs()
            root = ET.fromstring(strArea)
            aNodeQfieldSync[0].insert(0, root)
        else:
            nodecrs.text = self.conf.getCrs()

        tree.write(fileprj)
        return True


    def rewriteQfieldProject(self):
        qgisprj = self.getProjectFileQfield()
        if not qgisprj:
            self.log("getProjectFileQfield failed --> %s " % qgisprj)
            return False

        self.writeConfigGlobaleQfield(qgisprj)

        for layer in QgsProject.instance().mapLayers().values():
            self.writeParamsOnProject(qgisprj, layer)

    def isPhoto(self, field, configField):
        if not field.name() in configField.keys():
            return False

        if configField[field.name()]["type"] == "photo":
            return True
        return False

    def isDatetime(self, field, configField):
        if not field.name() in configField.keys():
            return False

        if configField[field.name()]["type"] == "date":
            return True
        return False

    def isBool(self, field, configField):
        if not field.name() in configField.keys():
            return False

        if configField[field.name()]["type"] == "bool":
            return True
        return False

    def isList(self, field, configField):
        if not field.name() in configField.keys():
            return False

        if configField[field.name()]["type"] == "list":
            return True
        return False

    def loadConfigField(self, layer):
        shpfile = layer.dataProvider().dataSourceUri()
        if not os.path.exists(shpfile):
            return False

        filename, file_extension = os.path.splitext(shpfile)
        if file_extension != ".shp":
            return False
        jsonfilename = os.path.basename(shpfile).replace(".shp", ".json")
        jsonFieldConfigPath = os.path.join(os.path.dirname(self.getPathQfieldProject()), jsonfilename)

        confField = self.read(jsonFieldConfigPath)

        if not confField:
            return False
        return confField

    def read(self, filePath):
        if not os.path.exists(filePath):
            return False

        params = ""

        file = open(filePath, "r")
        if not file:
            return False

        for line in file:
            params += line

        file.close()

        try:
            dctData = json.loads(params)
        except Exception as e:
            return False

        return dctData

    def writeParamsOnProject(self, fileprj, layer):
        if layer.type() != QgsMapLayer.VectorLayer:
            return False

        configField = self.loadConfigField(layer)

        if not configField:
            return False

        self.writeAlias(layer.name(), configField, fileprj)
        self.writeContraint(layer.name(), configField, fileprj)
        self.writeDefault(layer.name(), configField, fileprj)
        self.writeAccrochage(layer, fileprj)

        for field in layer.fields():
            if self.isPhoto(field, configField):
                self.writePhoto(layer.name(), field, fileprj)
            elif self.isDatetime(field, configField):
                self.writeDatetime(layer.name(), field, fileprj)
            elif self.isBool(field, configField):
                self.writeCmbYesNo(layer.name(), field, fileprj)
            elif self.isList(field, configField):
                self.writeList(layer.name(), field, fileprj, configField)


        if layer.name().lower() != "parcelle":
            self.writeHiddenField(layer.name(), fileprj)
        
        if layer.name().lower() == "parcelle":
            self.activeUnRecouvrement(layer, fileprj)

    def getLayerIdParcelle(self, layer, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot() 

        aRootLayerTreeGroup = root.findall('layer-tree-group')
        if len(aRootLayerTreeGroup) == 0:
            return False
        
        aLayerTreeGroup = aRootLayerTreeGroup[0].findall('layer-tree-group')
        if len(aLayerTreeGroup) == 0:
            return False
        
        for layerTreeGroup in aLayerTreeGroup:
            aTreeLayers = layerTreeGroup.findall('layer-tree-layer')
            if len(aTreeLayers) == 0:
                continue

            for treelayer in aTreeLayers:
                layername = self.extractLayernameBySource(treelayer.attrib["source"])
                if not layername:
                    continue
                
                if layername == layer.id():
                    return treelayer.attrib["id"]

        return False
    
    def extractLayernameBySource(self, source):
        if not source:
            return False
        
        lstSource = source.split('=')
        return lstSource[1] if isinstance(lstSource, list) and len(lstSource) == 2 else False
        
    def activeUnRecouvrement(self, layer, fileprj):
        layerIdParcelle = self.getLayerIdParcelle(layer, fileprj)
        if not layerIdParcelle:
            return False
        
        tree = ET.parse(fileprj)
        root = tree.getroot()

        aDigit = root.findall('properties')[0].findall('Digitizing')
        if len(aDigit) == 0:
            return False
        
        nodeDigit = aDigit[0]
        
        aIntersectionsList = nodeDigit.findall('AvoidIntersectionsList')
        if len(aIntersectionsList) == 0:
            data = """
                <AvoidIntersectionsList type="QStringList">
                    <value>%s</value>
                </AvoidIntersectionsList>
            """ % layerIdParcelle
            root = ET.fromstring(data) 
            nodeDigit.insert(0, root)
        else:
            data = """<value>%s</value>""" % layerIdParcelle
            root = ET.fromstring(data)
            aIntersectionsList[0].insert(0, root)

        
        aIntersectionsMode = nodeDigit.findall('AvoidIntersectionsMode')
        if len(aIntersectionsMode) == 0:
            data = """
                <AvoidIntersectionsMode type="int">2</AvoidIntersectionsMode>
            """
            root = ET.fromstring(data) 
            nodeDigit.insert(0, root)
        else:
            aIntersectionsMode[0].text = str(2)

        tree.write(fileprj)

    def isLayerInConfigList(self, layer):
        if layer.name().lower() in self.tableConfig:
            return True
        return False

    def writeAccrochage(self, layer, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aSnapping = root.findall('snapping-settings')
        if len(aSnapping) == 0:
            return False
        
        nodeSnapping = aSnapping[0]
        nodeSnapping.attrib["enabled"] = str(1)
        nodeSnapping.attrib["mode"] = str(3)

        aNodeLayer = nodeSnapping.findall('individual-layer-settings')[0].findall('layer-setting')

        for nodeLayer in aNodeLayer:
            if self.isLayerInConfigList(layer):
                nodeLayer.attrib["enabled"] = str(1)

        tree.write(fileprj)

    def writeContraint(self, layer, configField, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for constraintnode in nodeLayer.find("constraints").findall("constraint"):
                keyfield = constraintnode.attrib["field"]
                if not keyfield in configField.keys():
                    continue

                if configField[keyfield]["required"]:
                    constraintnode.attrib["notnull_strength"] = str(1)
                    constraintnode.attrib["constraints"] = str(1)

        tree.write(fileprj)
        return True

    def writeAlias(self, layer, configField, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for aliasnode in nodeLayer.find("aliases").findall("alias"):
                keyfield = aliasnode.attrib["field"]
                if not keyfield in configField.keys():
                    continue

                if not "alias" in configField[keyfield].keys():
                    continue

                if configField[keyfield]["alias"] is None or configField[keyfield]["alias"] == "":
                    continue

                aliasnode.attrib["name"] = configField[keyfield]["alias"]
        tree.write(fileprj)
        return True

    def writeDefault(self, layer, configField, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for defaultnode in nodeLayer.find("defaults").findall("default"):
                keyfield = defaultnode.attrib["field"]

                if not keyfield in configField.keys():
                    continue

                if not "default_value" in configField[keyfield].keys():
                    continue

                if configField[keyfield]["default_value"] is None or configField[keyfield]["default_value"] == "":
                    continue

                defaultnode.attrib["expression"] = " %s " % str(configField[keyfield]["default_value"])

        tree.write(fileprj)
        return True

    def writePhoto(self, layer, field, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for fieldnode in nodeLayer.find("fieldConfiguration").findall("field"):
                if fieldnode.attrib["name"] == field.name():
                    editWidgetNode = fieldnode.find("editWidget")
                    fieldnode.remove(editWidgetNode)
                    root = ET.fromstring(self.getStrImage())
                    fieldnode.insert(0, root)
                    break

        tree.write(fileprj)

    def writeList(self, layer, field, fileprj, configField):
        tableWhere = configField[field.name()]["tablesource"]
        fieldWhere = configField[field.name()]["field"]
        strWidget = self.getStrList(tableWhere, fieldWhere)

        if not strWidget:
            return False

        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for fieldnode in nodeLayer.find("fieldConfiguration").findall("field"):
                if fieldnode.attrib["name"] == field.name():
                    editWidgetNode = fieldnode.find("editWidget")
                    fieldnode.remove(editWidgetNode)
                    root = ET.fromstring(strWidget)
                    fieldnode.insert(0, root)
                    break

        tree.write(fileprj)


    def writeDatetime(self, layer, field, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for fieldnode in nodeLayer.find("fieldConfiguration").findall("field"):
                if fieldnode.attrib["name"] == field.name():
                    editWidgetNode = fieldnode.find("editWidget")
                    fieldnode.remove(editWidgetNode)
                    root = ET.fromstring(self.getStrDateTime())
                    fieldnode.insert(0, root)
                    break

        tree.write(fileprj)


    def writeCmbYesNo(self, layer, field, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for fieldnode in nodeLayer.find("fieldConfiguration").findall("field"):
                if fieldnode.attrib["name"] == field.name():
                    editWidgetNode = fieldnode.find("editWidget")
                    fieldnode.remove(editWidgetNode)
                    root = ET.fromstring(self.getStrCmbYesNo())
                    fieldnode.insert(0, root)
                    break

        tree.write(fileprj)

    def writeHiddenField(self, layer, fileprj):
        tree = ET.parse(fileprj)
        root = tree.getroot()
        aNodeLayer = root.findall('projectlayers')[0].findall('maplayer')
        for nodeLayer in aNodeLayer:
            if nodeLayer.find("layername").text != layer:
                continue

            for fieldnode in nodeLayer.find("fieldConfiguration").findall("field"):
                if fieldnode.attrib["name"] == "f1":
                    editWidgetNode = fieldnode.find("editWidget")
                    fieldnode.remove(editWidgetNode)
                    root = ET.fromstring(self.getStrHidden())
                    fieldnode.insert(0, root)
                    break

        tree.write(fileprj)

    def getClone(self, filename):
        path = os.path.join(os.path.dirname(filename), "clone.qgs")
        return path

    def getStrDateTime(self):
        wigdetDate = """
        <editWidget type="DateTime">
            <config>
              <Option type="Map">
                <Option type="bool" value="true" name="allow_null"/>
                <Option type="bool" value="true" name="calendar_popup"/>
                <Option type="QString" value="dd/MM/yyyy" name="display_format"/>
                <Option type="QString" value="dd/MM/yyyy" name="field_format"/>
                <Option type="bool" value="false" name="field_iso_format"/>
              </Option>
            </config>
          </editWidget>
        """
        return wigdetDate

    def getStrHidden(self):
        wigdetHidden = """
        <editWidget type="Hidden">
            <config>
              <Option/>
            </config>
          </editWidget>
          
        """
        return wigdetHidden

    def getStrCmbYesNo(self):
        widgetCmbYesNo = """
        <editWidget type="ValueMap">
            <config>
              <Option type="Map">
                <Option name="map" type="List">
                  <Option type="Map">
                    <Option name="" value="{2839923C-8B7D-419E-B84B-CA2FE9B80EC7}" type="QString"/>
                  </Option>
                  <Option type="Map">
                    <Option name="Oui" value="True" type="QString"/>
                  </Option>
                  <Option type="Map">
                    <Option name="Non" value="False" type="QString"/>
                  </Option>
                </Option>
              </Option>
            </config>
          </editWidget>
          
        """
        return widgetCmbYesNo

    def getStrList(self, table, field):
        sql = """
            SELECT v.id, v.libelle FROM public.sys_table_fields_list v
            INNER JOIN public.sys_table_fields t ON t.id = v.id_table_fields
            WHERE t.table = %s AND t.field = %s
        """ % (self.db.asString(table), self.db.asString(field))

        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return False

        strOption = ""
        for data in result:
            strOption += """
                  <Option type="Map">
                    <Option name="%s" type="QString" value="%s"/>
                  </Option>
            """ % (data["libelle"], data["libelle"])

        widgetList = """
          <editWidget type="ValueMap">
            <config>
              <Option type="Map">
                <Option name="map" type="List">
                  %s
                </Option>
              </Option>
            </config>
          </editWidget>
          
        """ % strOption
        return widgetList

    def getStrImage(self):
        widgetPhoto = """
          <editWidget type="ExternalResource">
            <config>
              <Option type="Map">
                <Option type="int" name="DocumentViewer" value="1"/>
                <Option type="int" name="DocumentViewerHeight" value="0"/>
                <Option type="int" name="DocumentViewerWidth" value="0"/>
                <Option type="bool" name="FileWidget" value="true"/>
                <Option type="bool" name="FileWidgetButton" value="true"/>
                <Option type="QString" name="FileWidgetFilter" value=""/>
                <Option type="Map" name="PropertyCollection">
                  <Option type="QString" name="name" value=""/>
                  <Option type="invalid" name="properties"/>
                  <Option type="QString" name="type" value="collection"/>
                </Option>
                <Option type="int" name="RelativeStorage" value="1"/>
                <Option type="int" name="StorageMode" value="0"/>
              </Option>
            </config>
          </editWidget>
          
        """
        return widgetPhoto





