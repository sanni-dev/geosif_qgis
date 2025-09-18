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
import shutil
from project.utils.sqlite import SqliteDb
from datetime import datetime
import time
from project.transfert.sendonmobile import SendingProtocole
from config import Config
from project.utils.timertask import Timetask
from project.utils.logwriter import LogWriter


class SqliteBuilder:
    def __init__(self, data):
        self.data = data
        self.conf = Config()
        self.log = LogWriter("C:/tmp/geosif-v2")
        self.timetask = Timetask()

    def setTmpFolder(self, tmpfolder):
        self.tmpfolder = tmpfolder

    def getTmpFolder(self):
        return self.tmpfolder

    def setADBPath(self, adbpath):
        self.adbpath = adbpath

    def getADBPath(self):
        return self.adbpath

    def setVersionForms(self, versionForms):
        self.versionForms = versionForms

    def getVersionForms(self):
        return self.versionForms

    def setKpiAssetForms(self, kpiasset):
        self.kpiasset = kpiasset

    def getKpiAssetForms(self):
        return self.kpiasset

    def build(self):
        self.log.write("--start sqlbuilder build ---")
        resultSqlFile = self.copySqlitefileToTm()
        if not resultSqlFile:
            print("file sqlite not found")
            return False

        pathsInstancesSqlite = resultSqlFile[0]
        pathsFormsSqlite = resultSqlFile[1]

        isVersionInitiate = self.getFormsVersionFromSqlite(pathsFormsSqlite)
        if not isVersionInitiate:
            print("version not initiate")
            return False

        self.addDataInSqlite(pathsInstancesSqlite)
        return pathsInstancesSqlite

    def getFormsVersionFromSqlite(self, pathsFormsSqlite):
        odb = SqliteDb(pathsFormsSqlite)
        if not odb.isConnected:
            print("pas de connexion avec %s " % pathsFormsSqlite)
            return False

        sql = """
            select jrFormId as kpi_asset_uid, jrVersion as version 
            from forms where displayName like '%reconnaissance%' 
            order by _id desc limit 1
        """
        res = odb.selectAsArray(sql)
        if len(res) == 0 or not res:
            return False

        self.setVersionForms(res[0]["version"])
        self.setKpiAssetForms(res[0]["kpi_asset_uid"])
        return True

    def getNextValIncrement(self):
        sql = "select max(_id)+1 as nextval from instances"
        res = self.db.selectAsArray(sql)

        if len(res) == 0 or not res:
            return 1

        if res[0]["nextval"] is None:
            return 1

        return res[0]["nextval"]

    def addDataInSqlite(self, pathsqlite):

        self.log.write("--addDataInSqlite %s ---" % pathsqlite)
        self.db = SqliteDb(pathsqlite)

        if not self.db.isConnected:
            print("pas de connexion avec %s " % pathsqlite)
            return False

        self.timetask.start()
        self.increment = self.getNextValIncrement()
        self.log.write("--getNextValIncrement duration = %s ---" % self.timetask.stop())
        for data in self.data:
            self.timetask.start()
            self.addData(data)
            self.increment += 1
            self.log.write("--addData %s done duration = %s ---" % (self.increment, self.timetask.stop()))

        self.db.close()
        self.log.write("-- close DB addDataInSqlite end---")

    def getIncrement(self):
        return self.increment

    def buildName(self, data):
        return data["displayname"]

    def buildXmlPath(self, data):
        return "{0}-{1}/{0}-{1}.xml".format(data["id_parcelle"], data["kpi_asset_uid"])

    def buildVersion(self, data):
        return data["version_data"].replace('"', '')

    def buildCreated(self, data):
        s = data["date_created"]
        d = datetime.strptime(s, "%d/%m/%Y %H:%M:%S")
        second = time.mktime(d.timetuple())
        return int(second)

    def addData(self, data):
        sql = """
            INSERT INTO instances (_id, displayName, submissionUri, canEditWhenComplete, instanceFilePath, 
            jrFormId, jrVersion, status, date) 
            VALUES ({0}, {1}, null, 'true', {2}, {3}, {4}, 'incomplete',  {5})
        """.format(
            self.getIncrement(),
            self.db.asString(self.buildName(data)),
            self.db.asString(self.buildXmlPath(data)),
            self.db.asString(self.getKpiAssetForms()),
            self.db.asString(self.getVersionForms()),
            self.db.asString(self.buildCreated(data)),
        )

        self.log.write(sql)
        res = self.db.query(sql)
        return res


    def getSqliteOriginePath(self):
        oSend = SendingProtocole()
        oSend.setADB(self.getADBPath())
        pathInstances, pathForms = oSend.loadInstancesDbOnRepository(self.conf.getProjectPath())

        if not os.path.exists(pathInstances):
            return False, False
        return pathInstances, pathForms

    def isValidSqlite(self, file):
        if file[:5] == "forms" or file[:9] == "instances":
            return True
        return False

    def copySqlitefileToTm(self):
        srcSqliteInstances, srcPathForms = self.getSqliteOriginePath()
        folderDst = self.getTmpFolder()
        if not os.path.exists(srcSqliteInstances):
            print(" fichier not found ---> %s" % srcSqliteInstances)
            return False

        dirs = os.listdir(os.path.dirname(srcSqliteInstances))
        for file in dirs:
            fileSqlite = os.path.join(os.path.dirname(srcSqliteInstances), file)
            if self.isValidSqlite(file) and os.path.isfile(fileSqlite):
                shutil.copy(fileSqlite, folderDst)
                os.remove(fileSqlite)

        if os.path.exists(os.path.join(folderDst, "instances.db")) and os.path.exists(os.path.join(folderDst, "forms.db")):
            return os.path.join(folderDst, "instances.db"), os.path.join(folderDst, "forms.db")

        print(" fichier not found ---> %s" % os.path.join(folderDst, "instances.db"))
        return False

    def copyFormsSqlite(self):
        srcSqliteInstances, srcPathForms = self.getSqliteOriginePath()
        folderDst = self.getTmpFolder()
        if not os.path.exists(srcPathForms):
            print(" fichier not found ---> %s" % srcPathForms)
            return False
        shutil.copy(srcPathForms, folderDst)

        if os.path.exists(os.path.join(folderDst, "forms.db")):
            return os.path.join(folderDst, "forms.db")
        return False

    def loadVersionsFormsForXML(self):
        pathsFormsSqlite = self.copyFormsSqlite()
        if not pathsFormsSqlite:
            print("forms not exits")
            return False

        isInitiateVersion = self.getFormsVersionFromSqlite(pathsFormsSqlite)
        if not isInitiateVersion:
            print("isInitiateVersion not exits")
            return False

        return self.getKpiAssetForms(), self.getVersionForms()