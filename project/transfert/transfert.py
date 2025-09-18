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
from .reconnaissance import Reconnaissance
from .retour import Retour
from project.utils.db import Db
from pathlib import Path
import os
import shutil
import uuid
import tempfile
from .utils import Util
import platform
from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter

class Transfert:
    modeDevHook = False
    pathdev = "C:/tmp/geosif-v2/"
    pathprod = tempfile.gettempdir()
    def __init__(self):
        self.log = LogWriter("C:/tmp/geosif-v2")
        self.timetask = Timetask()
        self.db = Db()
        self.tmprepositoryuniq = None
        self.util = Util()

    def setTmpRepository(self, tmprepository):
        self.tmprepository = tmprepository
        self.buildRepositoryUniq()

    def setModeDevHook(self, modeDevHook):
        self.modeDevHook = modeDevHook
        pathRepository = self.pathdev if self.modeDevHook else self.pathprod
        self.setTmpRepository(pathRepository)

    def getTmpRepository(self):
        return self.tmprepository

    def setLotId(self, idlot):
        self.idlot = idlot

    def getLotId(self):
        return self.idlot

    def setTmpRepositoryUniq(self, tmprepositoryuniq):
        self.tmprepositoryuniq = tmprepositoryuniq

    def getTmpRepositoryUniq(self):
        return self.tmprepositoryuniq

    def setMobileRepository(self, mobilerepository):
        self.mobilerepository = mobilerepository

    def getMobileRepository(self):
        return self.mobilerepository

    def buildRepositoryUniq(self):
        repos = "geosif-v2-%s" % uuid.uuid4()
        pathTmp = os.path.join(self.getTmpRepository(), repos)
        path = Path(pathTmp)
        path.mkdir(parents=True)
        self.setTmpRepositoryUniq(pathTmp)

    def launchReconnaissance(self):
        if self.tmprepository is None:
            print("log repository not defined -- transfert.py")
            return False

        repos = "geosif-v2-mb%s" % uuid.uuid4()
        pathTmp = os.path.join(self.getTmpRepository(), repos)
        path = Path(pathTmp)
        path.mkdir(parents=True)

        self.setMobileRepository(pathTmp)

        oReconnaissance = Reconnaissance(self.db, self.getADBPath())
        oReconnaissance.setModeDevHook(self.modeDevHook)
        oReconnaissance.setLotId(self.getLotId())
        oReconnaissance.setTmpRepository(self.getTmpRepositoryUniq())
        oReconnaissance.setMobileRepository(self.getMobileRepository())
        oReconnaissance.exec()
        #self.deleteCacheFiles()
        self.util.setNormalCursor()

    def deleteCacheFiles(self):
        dir = self.getTmpRepositoryUniq()
        path = dir.replace("/", "\\")
        modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
        shutil.rmtree(modified_path)

    def getADBPath(self):
        path = os.path.realpath(os.path.join(os.path.dirname(__file__), '../../libexterne/platform-tools/adb.exe'))
        return path

    def launchRetour(self):
        if self.tmprepository is None:
            print("log repository not defined -- transfert.py")
            return False
        self.util.setWaitingCursor()
        reposToGenerateData = self.getTmpRepositoryUniq()
        oRetour = Retour(reposToGenerateData, self.getADBPath())
        oRetour.setModeDevHook(self.modeDevHook)
        oRetour.setLotId(self.getLotId())
        oRetour.setTmpRepository(self.getTmpRepository())
        data, sheetfolder = oRetour.exec()
        self.util.setNormalCursor()
        return data, sheetfolder

    def sendKoboForms(self, data, asheetfolder):
        reposToGenerateData = self.getTmpRepositoryUniq()
        oRetour = Retour(reposToGenerateData, self.getADBPath())
        oRetour.setTmpRepository(self.getTmpRepository())
        bres = oRetour.buildSqliteData(data)

        if not bres:
            return False

        self.log.write("send fiche start")
        self.timetask.start()
        oRetour.sendFiche(asheetfolder)
        self.log.write("oRetour.sendFiche finished on %s " % self.timetask.stop())
        self.log.write("send sendSqlite start")
        self.timetask.start()
        oRetour.sendSqlite()
        self.log.write("oRetour.sendSqlite finished on %s " % self.timetask.stop())
