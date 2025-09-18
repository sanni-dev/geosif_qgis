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
import os
from .datareader.datareader import DataReader
from .shape.shape import Shape
from .map.mapreader import MapReader
from .export_qfield.exportqfield import ExportQfield
from qgis.utils import iface
from qgis.core import QgsProject, QgsLayerTreeLayer, QgsSnappingConfig
import shutil
import pathlib
from qgis.PyQt.QtWidgets import QMessageBox
from .sendonmobile import SendingProtocole
from .utils import Util
from project.utils.location import Location

class Reconnaissance:
    modeDevHook = False
    rootLibelle = "Context"
    def __init__(self, db, adbpath):
        self.db = db
        self.adbpath = adbpath

    def setLotId(self, lotid):
        self.lotid = lotid

    def getLotId(self):
        return self.lotid

    def setModeDevHook(self, modeDevHook):
        self.modeDevHook = modeDevHook

    def getParcellesInLot(self):
        sql = """
            SELECT p.id FROM parcelle p
            INNER JOIN lot_parcelle lp ON lp.id_parcelle = p.id 
            INNER JOIN lot l ON l.id = id_lot 
            WHERE l.id = '%s'
        """ % self.getLotId()

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return False
        data = []
        for parcelle in res:
            data.append(parcelle["id"])

        return data

    def createIfNotExists(self, dirname):
        if not os.path.exists(dirname) or not os.path.isdir(dirname):
            pathlib.Path(dirname).mkdir(parents=True, exist_ok=True)
        return True

    def setTmpRepository(self, tmprepository):
        self.createIfNotExists(tmprepository)
        self.tmprepository = tmprepository

    def getTmpRepository(self):
        return self.tmprepository

    def setMobileRepository(self, mobilerepository):
        self.createIfNotExists(mobilerepository)
        self.mobilerepository = mobilerepository

    def getMobileRepository(self):
        return self.mobilerepository


    def getJsonOnTemporaryFolder(self):
        aJsonFile = []
        for f in os.listdir(self.getTmpRepository()):
            path = os.path.join(self.getTmpRepository(), f)
            if os.path.isfile(path):
                root, extension = os.path.splitext(path)
                if extension == '.json':
                    aJsonFile.append(path)
        return aJsonFile

    def isMobileConnected(self):
        if self.modeDevHook:
            return True
        oSend = SendingProtocole()
        oSend.setADB(self.adbpath)
        return oSend.isMobileConnected()

    def _ecrase(self):
        fileoriginal = "D:/workspace-geosif/geosifDATA-BL/geosifv2-origine.qgs"
        fileerreur = "D:/workspace-geosif/geosifDATA-BL/geosifv2.qgs"

        shutil.copy(fileoriginal, fileerreur)
        project = QgsProject.instance()
        project.read(fileerreur)

    def exec_debug(self):
        self._ecrase()
        aParcelle = self.getParcellesInLot()
        if not aParcelle:
            aParcelle = []

        self.setIdParcelles(aParcelle)
        self.saveCurrentQgsfileOnTmp()
        self.changeSystemLayerToShape()

    def markParcelleLocationToTerrain(self):
        aParcelle = self.getIdParcelles()
        oLocation = Location("terrain")
        for id_parcelle in aParcelle:
            oLocation.update(id_parcelle)

    def exec(self):
        aParcelle = self.getParcellesInLot()

        if not aParcelle:
            aParcelle = []

        self.setIdParcelles(aParcelle)
        self.saveCurrentQgsfileOnTmp()
        self.changeSystemLayerToShape()
        self.copyconfigJsonLayer()
        self.exportToQfield()
        self.reloadCurrentQgsfileFromTmp()
        self.sendDataToMobile()
        self.markParcelleLocationToTerrain()
        return True

    def reloadCurrentQgsfileFromTmp(self):
        project = QgsProject.instance()
        project.write()
        pathSrc = os.path.join(self.getTmpRepository(), self.getOrigineName())

        if not os.path.exists(pathSrc):
            return False
        shutil.copy(pathSrc, project.absoluteFilePath())
        project.read(project.absoluteFilePath())
        project.write()

    def getOrigineName(self):
        return "origine.qgs"

    def saveCurrentQgsfileOnTmp(self):
        project = QgsProject.instance()
        project.write()
        pathDest = os.path.join(self.getTmpRepository(), self.getOrigineName())

        if os.path.exists(pathDest):
            os.remove(pathDest)
        shutil.copy(project.absoluteFilePath(), pathDest)

    def copyconfigJsonLayer(self):
        aJsonFile = self.getJsonOnTemporaryFolder()
        for jsonfile in aJsonFile:
            shutil.copy(jsonfile, self.getMobileRepository())
        pass

    def exportToQfield(self):
        oExport = ExportQfield(iface, self.db)
        oExport.setExportFolder(self.getMobileRepository())
        oExport.setIdlot(self.getLotId())
        oExport.export()

    def setIdParcelles(self, aParcelle):
        self.aParcelle = aParcelle

    def getIdParcelles(self):
        return self.aParcelle

    def changeSystemLayerToShape(self):
        aTable = self.getTablesSystem()
        if not aTable:
            return False

        oMap = MapReader()
        layerLot = oMap.getLayerFromTable("lot")

        aLayerAvoidIntersection = []
        if layerLot:
            layerLot.setCustomProperty("QFieldSync/is_geometry_locked", "true")

        # oConfigSnaping = QgsSnappingConfig()
        # oConfigSnaping.setEnabled(True)
        # oConfigSnaping.setMode(QgsSnappingConfig.AdvancedConfiguration)
        for table in aTable:

            layerPg = oMap.getLayerFromTable(table)

            if not layerPg: # case layer is not loaded in map
                print("layer not found")
                continue

            oData = DataReader(self.db)
            oData.setTableName(table)
            data = oData.get(self.getIdParcelles())

            oShape = Shape()
            oShape.setTmpRepository(self.tmprepository)

            if len(data) == 0:
                oShape.setTableName(table)
            else:
                oShape.setDataLayer(data)

            layerPgContext = layerPg.clone()
            layerPgContext.setName(layerPgContext.name() + " (hors lot)")
            layerPgContext.setCustomProperty("QFieldSync/is_geometry_locked", "true")

            Util().filterContext(self.db, self.getLotId(), layerPgContext)

            layerSHP = oShape.create()
            layerSHP = oMap.replaceLayerPgToShape(layerPg, layerSHP)
            layerSHP.setCustomProperty("QFieldSync/action", "offline")
            aLayerAvoidIntersection.append(layerSHP)
            if self.isExistRootContext() == False:
                root = self.createRootContext()
            else:
                root = self.getRootContext()

            QgsProject.instance().addMapLayer(layerPgContext, False)
            nodeLayer = QgsLayerTreeLayer(layerPgContext)
            root.insertChildNode(0, nodeLayer)
            nodeLayer.setExpanded(False)


        # QgsProject.instance().setSnappingConfig(oConfigSnaping)
        # QgsProject.instance().setAvoidIntersectionsMode(QgsProject.AvoidIntersectionsMode(2))
        # QgsProject.instance().setAvoidIntersectionsLayers(aLayerAvoidIntersection)
        root.setExpanded(False)
        QgsProject.instance().write()
        """
        oConfigSnaping = QgsSnappingConfig()
        oConfigSnaping.setEnabled(True)
        oConfigSnaping.setMode(QgsSnappingConfig.AdvancedConfiguration)

        for layer in aLayerAvoidIntersection:
            oConfigSnaping.setIndividualLayerSettings(layer, QgsSnappingConfig.IndividualLayerSettings(True, 1, 12, 1))

        QgsProject.instance().setSnappingConfig(oConfigSnaping)
        QgsProject.instance().setAvoidIntersectionsMode(QgsProject.AvoidIntersectionsMode(2))
        QgsProject.instance().setAvoidIntersectionsLayers(aLayerAvoidIntersection)

        QgsProject.instance().write()
        """
        return True

    def setIdLayerParcelleDigit(self, idlayer):
        self.idlayerdigit = idlayer

    def getIdLayerParcelleDigit(self):
        return self.idlayerdigit

    def isExistRootContext(self):
        root = QgsProject.instance().layerTreeRoot()
        rootContext = root.findGroup(self.rootLibelle)
        if rootContext :
            return True
        else :
            return False

    def getRootContext(self):
        root = QgsProject.instance().layerTreeRoot()
        rootEtiquette = root.findGroup(self.rootLibelle)
        return rootEtiquette

    def createRootContext(self):
        root = QgsProject.instance().layerTreeRoot()
        rootEtiquette = root.insertGroup(0, self.rootLibelle)
        return rootEtiquette

    def getTablesSystem(self):
        sql = """
            SELECT sys_tablename FROM sys_configuration_table 
        """
        aRes = self.db.selectAsArray(sql)
        if not aRes or len(aRes) == 0:
            return False
        aresult = []
        for data in aRes:
            aresult.append(data["sys_tablename"])

        return aresult

    def sendQfield(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setNomLot(self.getNomLot())
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.setQfieldRepository(self.getMobileRepository())
        oSendingProtocole.transfertQfield()
        oSendingProtocole.transfertLot(self.getLotId())

    def getNomLot(self):
        sql = """
            select nom from lot where id = %s 
        """ % self.db.asString(self.getLotId())
        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return ""
        return result[0]["nom"]

    def rebootDevice(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.rebootDevice()

    def sendDataToMobile(self):
        if self.modeDevHook:
            return True
        self.sendQfield()
        return True
