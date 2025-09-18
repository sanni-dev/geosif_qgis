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

from project.utils.db import Db
from .modulesretour.createfiche import CreateFiche
from .modulesretour.sqlitebuilder import SqliteBuilder
from .sendonmobile import SendingProtocole
from .reconnaissance import Reconnaissance
from .modulesretour.entity.parcelle import Parcelle
from .modulesretour.entity.others import Others
from .map.addparcelle import AddParcelle
from .map.addothers import AddOthers
from .error.imagebuilder import ImageBuilder
import uuid
import shutil
import pathlib
from qgis.PyQt.QtWidgets import QMessageBox
from .export_qfield.exportqfield import ExportQfield
from qgis.utils import iface
from qgis.core import QgsProject
import platform
from project.utils.location import Location
from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter

class Retour:
    modeDevHook = False
    rootLibelle = "Context"
    def __init__(self, reposToGenerateKobo, adbpath):
        self.db = Db()
        self.repositoryToGenerateData = reposToGenerateKobo
        self.qfielrepository = reposToGenerateKobo + "/qfield"
        self.adbpath = adbpath
        self.clearRepositoryGenerated()

    def setModeDevHook(self, modeDevHook):
        self.modeDevHook = modeDevHook

    def createIfNotExists(self, dirname):
        if not os.path.exists(dirname) or not os.path.isdir(dirname):
            pathlib.Path(dirname).mkdir(parents=True, exist_ok=True)
        return True

    def setTmpRepository(self, tmprepository):
        self.createIfNotExists(tmprepository)
        self.tmprepository = tmprepository

    def getTmpRepository(self):
        return self.tmprepository

    def setLotId(self, lotid):
        self.lotid = lotid

    def getLotId(self):
        return self.lotid

    def setAdbPathInstall(self, adbpath):
        self.adbpath = adbpath

    def getAdbPathInstall(self):
        return self.adbpath

    def setIdParcelles(self, aParcelle):
        self.aParcelle = aParcelle

    def getIdParcelles(self):
        return self.aParcelle

    def setSqlitePath(self, pathsqlite):
        self.pathsqlite = pathsqlite

    def getSqlitePath(self):
        return self.pathsqlite

    def setQfieldRepository(self, qfielrepository):
        self.qfielrepository = qfielrepository

    def getQfieldRepository(self):
        return self.qfielrepository

    def getRepositorySheet(self):
        return self.repositoryToGenerateData+"/sheet"

    def clearRepositoryGenerated(self):
        if os.path.isdir(self.getRepositorySheet()):
            repository = self.getRepositorySheet()
            path = repository.replace("/", "\\")
            modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
            shutil.rmtree(modified_path)

        if os.path.exists(self.repositoryToGenerateData+"/instances.db"):
            os.remove(self.repositoryToGenerateData+"/instances.db")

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

    def isMobileConnected(self):
        oSend = SendingProtocole()
        oSend.setADB(self.adbpath)
        return oSend.isMobileConnected()

    def markParcelleLocationToTerrain(self):
        aParcelle = self.getIdParcelles()
        oLocation = Location("terrain")
        for id_parcelle in aParcelle:
            oLocation.update(id_parcelle)

    def exec(self):

        oTimetask = Timetask()
        oLogWriter = LogWriter("C:/tmp/geosif-v2")
        data = []
        asheetfolder = []
        aListParcelle = self.getParcellesInLot()

        if not aListParcelle:
            return data, asheetfolder

        if len(aListParcelle) == 0:
            return data, asheetfolder

        oTimetask.start()
        if aListParcelle: # if parcelle have sheet
            self.setIdParcelles(aListParcelle)
            resultVersion = self.readVersionForm()

            if not resultVersion:
                return data, asheetfolder

            data = []
            for id_parcelle in self.getIdParcelles():
                self.id_parcelle = id_parcelle
                aDataSheet, sheetFolder = self.buildFicheRepository(resultVersion)
                asheetfolder.append(sheetFolder)
                if not aDataSheet:
                    continue

                for dataSheet in aDataSheet:
                    data.append(dataSheet)

        duration = oTimetask.stop()
        oLogWriter.write("buildFicheRepository finised in %s" % duration )

        self.buildQfieldExport(aListParcelle)
        
        oTimetask.start()
        self.sendDataToMobile()
        duration = oTimetask.stop()
        oLogWriter.write("sendDataToMobile finised in %s" % duration )
        
        oTimetask.start()
        self.markParcelleLocationToTerrain()
        duration = oTimetask.stop()
        oLogWriter.write("markParcelleLocationToTerrain finised in %s" % duration )

        return data, asheetfolder

    def readVersionForm(self):
        data = {}
        oSqliteBuilder = SqliteBuilder(data)
        oSqliteBuilder.setTmpFolder(self.repositoryToGenerateData)
        oSqliteBuilder.setADBPath(self.adbpath)
        resultVersion = oSqliteBuilder.loadVersionsFormsForXML()
        if not resultVersion:
            return False
        return resultVersion

    def buildFicheRepository(self, resultVersion):
        oCreateFiche = CreateFiche(self.id_parcelle)
        oCreateFiche.setDb(self.db)
        oCreateFiche.setTmpFolder(self.repositoryToGenerateData)
        oCreateFiche.setVersionForms(resultVersion)
        data = oCreateFiche.create()
        return data, oCreateFiche.getWorkingFolder()

    def buildSqliteData(self, data):
        oSqliteBuilder = SqliteBuilder(data)
        oSqliteBuilder.setTmpFolder(self.repositoryToGenerateData)
        oSqliteBuilder.setADBPath(self.adbpath)
        pathsqlite = oSqliteBuilder.build()

        if not pathsqlite:
            print("no sqlite file ")
            return False

        self.setSqlitePath(pathsqlite)
        return True

    def addToMapParcelle(self, layer):
        oAddParcelle = AddParcelle()
        oAddParcelle.addParcelle(layer)

    def addToMapOthers(self, aLayers):
        oAddOthers = AddOthers()
        oAddOthers.replaceLayer(aLayers)
        oAddOthers.setReadOnlyLot()

    def buildQfieldExport(self, aListParcelle):

        oLogWriter = LogWriter("C:/tmp/geosif-v2")
        oLogWriter.write("start buildQfieldExport ---")
        self.saveCurrentQgsfileOnTmp()

        repos = "geosif-v2-mb-%s" % uuid.uuid4()
        pathTmp = os.path.join(self.getTmpRepository(), repos, "qfield")

        if not os.path.isdir(pathTmp):
            path = pathlib.Path(pathTmp)
            path.mkdir(parents=True)

        self.setPathSavingQfield(pathTmp)

        oTimetask = Timetask()
        for id_parcelle in aListParcelle:
            oLogWriter.write("start task on %s ---" % id_parcelle)
            oTimetask.start()
            layer = self.buildShapeParcelleObject(id_parcelle)
            self.addToMapParcelle(layer)

            oImage = ImageBuilder(self.db, id_parcelle)
            oImage.setSavingRepository(self.getPathSavingQfield())
            oImage.buildGlobal()
            oImage.buildError()
            
            duration = oTimetask.stop()
            oLogWriter.write("end task --- duration = %s" % duration)

        oTimetask.start()
        aLayers = self.buildShapeForOthers(aListParcelle)
        self.addToMapOthers(aLayers)
        QgsProject.instance().write()
        duration = oTimetask.stop()
        oLogWriter.write("traitement others layers and write prj duration = %s" % duration)

        oTimetask.start()
        self.exportToQfield()
        duration = oTimetask.stop()
        oLogWriter.write("exportToQfield duration = %s" % duration)

        
        oTimetask.start()
        self.reloadCurrentQgsfileFromTmp()
        duration = oTimetask.stop()
        oLogWriter.write("reloadCurrentQgsfileFromTmp duration = %s" % duration)

    def getJsonOnTemporaryFolder(self):
        aJsonFile = []
        for f in os.listdir(self.getPathSavingQfield()):
            path = os.path.join(self.getPathSavingQfield(), f)
            if os.path.isfile(path):
                root, extension = os.path.splitext(path)
                if extension == '.json':
                    aJsonFile.append(path)
        return aJsonFile

    def copyconfigJsonLayer(self):
        aJsonFile = self.getJsonOnTemporaryFolder()
        for jsonfile in aJsonFile:
            shutil.copy(jsonfile, self.qfielrepository)

    def copyError(self):
        for f in os.listdir(self.getPathSavingQfield()):
            path = os.path.join(self.getPathSavingQfield(), f)
            if os.path.isdir(path):
                shutil.copytree(path, os.path.join(self.qfielrepository, os.path.basename(path)))

    def exportToQfield(self):
        pathsaving = os.path.join(self.repositoryToGenerateData, "qfield")

        if not os.path.isdir(pathsaving):
            path = pathlib.Path(pathsaving)
            path.mkdir(parents=True)

        self.copyconfigJsonLayer()

        oExport = ExportQfield(iface, self.db)
        oExport.setExportFolder(pathsaving)
        oExport.setIdlot(self.getLotId())
        oExport.export()

        self.copyError()

    def setPathSavingQfield(self, tmp):
        self.qfieldtmpsaving = tmp

    def getPathSavingQfield(self):
        return self.qfieldtmpsaving

    def buildShapeParcelleObject(self, id_parcelle):
        oParcelle = Parcelle(self.db)
        pathsaving = self.getPathSavingQfield()
        oParcelle.setPathSaving(pathsaving)
        oParcelle.setIdParcelle(id_parcelle)
        return oParcelle.createShape()

    def buildShapeForOthers(self, aListParcelle):
        oOthers = Others(self.db)
        pathsaving = self.getPathSavingQfield()
        oOthers.setPathSaving(pathsaving)
        oOthers.setLotId(self.getLotId())
        return oOthers.createShapes(aListParcelle)

    def buildQfieldExportOld(self, aListParcelle):
        oQfiedExport = Reconnaissance(self.db)
        repos = "geosif-v2-%s" % uuid.uuid4()
        pathTmp = os.path.join(self.getTmpRepository(), repos)
        oQfiedExport.setTmpRepository(pathTmp)
        pathsaving = os.path.join(self.repositoryToGenerateData, "qfield")
        oQfiedExport.setMobileRepository(pathsaving)
        oQfiedExport.setIdParcelles(aListParcelle)
        oQfiedExport.build()

    def sendFiche(self, asheetfolder):
        if not asheetfolder:
            return False

        if len(asheetfolder) == 0:
            return False

        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setADB(self.adbpath)
        for sheetRepository in asheetfolder:
            if not sheetRepository or str(sheetRepository) == "":
                continue

            if not os.path.exists(str(sheetRepository)):
                continue

            oSendingProtocole.setRepositorySrc(str(sheetRepository))
            oSendingProtocole.transfertFiche()

    def sendSqlite(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.setSqliteFile(self.getSqlitePath())
        oSendingProtocole.transfertSqlite()

    def sendRetourTxt(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setNomLot(self.getNomLot())
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.transfertRetour()

    def sendQfield(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setNomLot(self.getNomLot())
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.setQfieldRepository(self.getQfieldRepository())
        oSendingProtocole.transfertQfield()
        oSendingProtocole.transfertLot(self.getLotId())

    def getOrigineName(self):
        return "retour-origine.qgs"

    def saveCurrentQgsfileOnTmp(self):
        project = QgsProject.instance()
        project.write()
        pathDest = os.path.join(self.getTmpRepository(), self.getOrigineName())

        if os.path.exists(pathDest):
            os.remove(pathDest)
        shutil.copy(project.absoluteFilePath(), pathDest)


    def reloadCurrentQgsfileFromTmp(self):
        project = QgsProject.instance()
        project.write()
        pathSrc = os.path.join(self.getTmpRepository(), self.getOrigineName())

        if not os.path.exists(pathSrc):
            return False
        shutil.copy(pathSrc, project.absoluteFilePath())
        project.read(project.absoluteFilePath())
        project.write()

    def rebootDevice(self):
        oSendingProtocole = SendingProtocole()
        oSendingProtocole.setADB(self.adbpath)
        oSendingProtocole.rebootDevice()

    def sendDataToMobile(self):
        if self.modeDevHook:
            return True
        self.sendQfield()
        self.sendRetourTxt()
        return True

    def getNomLot(self):
        sql = """
            select nom from lot where id = %s 
        """ % self.db.asString(self.getLotId())
        result = self.db.selectAsArray(sql)
        if not result or len(result) == 0:
            return ""
        return result[0]["nom"]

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
