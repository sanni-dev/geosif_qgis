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
import subprocess
import os
import uuid

class SendingProtocole:
    sqlitefile = False
    pathkobodefault = "/sdcard/Android/data/org.koboc.collect.android/files/projects"
    pathkobodev = "/sdcard/test-transfert"
    pathqfield = r"/sdcard/Android/data/ch.opengis.qfield/files/Imported Projects/qfield"
    lot_file = "lot.txt"
    def __init__(self):
        self.pathkobo = self.pathkobodefault

    def setADB(self, adbcmd):
        self.adbcmd = adbcmd

    def getADB(self):
        return self.adbcmd

    def setQfieldRepository(self, qfielrepository):
        self.qfielrepository = qfielrepository

    def getQfieldRepository(self):
        return self.qfielrepository

    def setRepositorySrc(self, repositorysrc):
        self.repositorysrc = repositorysrc

    def getRepositorySrc(self):
        return self.repositorysrc

    def setRepositoryMobileFiche(self, repositorymobilefiche):
        self.repositorymobilefiche = repositorymobilefiche

    def getRepositoryMobileFiche(self):
        return self.repositorymobilefiche

    def setUuidProject(self, uuidprj):
        self.uuidprj = uuidprj

    def getUuidProject(self):
        return self.uuidprj

    def setSqliteFile(self, sqlitefile):
        self.sqlitefile = sqlitefile

    def getSqliteFile(self):
        return self.sqlitefile

    def calculUuidProject(self):
        command = [self.getADB(), "shell", "ls" ,self.pathkobo]
        linesFolder = self.execCmd(command)
        aFolder = linesFolder.split("\n")
        if len(aFolder) >= 1:
            self.setUuidProject(aFolder[0].strip())
            return True
        return False

    def buildPathDestAndroidSheet(self):
        uuidproject = self.getUuidProject()
        repoinstance = "instances"
        return self.pathkobo + "/" + uuidproject+ "/" +repoinstance + "/"

    def buildPathDestAndroidSqlite(self):
        uuidproject = self.getUuidProject()
        metadata = "metadata"
        return self.pathkobo + "/" + uuidproject+ "/" +metadata + "/"

    def isMobileConnected(self):
        cmd = [self.adbcmd, "devices"]
        output = self.execCmd(cmd)
        a = output.split("\n")
        if len(a) < 4:
            return False
        elif a[1].strip() == "":
            return False
        return True

    def openMessage(self, msg):
        print(msg)

    def getListFiche(self):
        path = self.getRepositorySrc()
        return os.listdir(path)

    def getRepositoryMobileQfield(self):
        return self.pathqfield

    def clearMobileRepository(self):
        command = [self.getADB(), "shell", "rm -rf", r'"%s"' % self.getLotRepositoryMobile()]
        self.execCmd(command)

    def transfertQfield(self):
        self.clearMobileRepository()
        pathSrc = self.getQfieldRepository()
        self.buildRepertoireLot()

        # ne regarde que deux niveaux recursives
        for path in os.listdir(pathSrc):
            # check if current path is a file
            if os.path.isfile(os.path.join(pathSrc, path)):
                file = os.path.join(pathSrc, path)
                command = [self.getADB(), "push", str(file).replace("\\", "/"), self.getLotRepositoryMobile().replace("\\", "/")]
                self.execCmd(command)
            elif os.path.isdir(os.path.join(pathSrc, path)):
                dir = os.path.join(pathSrc, path)
                dest = os.path.join(self.getLotRepositoryMobile(), path)
                command = [self.getADB(), "shell", "mkdir -p", r'"%s"' % str(dest).replace("\\", "/")]
                self.execCmd(command)
                for path2level in os.listdir(dir):
                    if os.path.isfile(os.path.join(dir, path2level)):
                        file = os.path.join(dir, path2level)
                        command = [self.getADB(), "push", str(file).replace("\\", "/"), str(dest).replace("\\", "/")]
                        self.execCmd(command)

        return True

    def setNomLot(self, nomlot):
        self.nomLot = nomlot

    def getNomLot(self):
        return self.nomLot

    def getLotRepositoryMobile(self):
        lotMobileRepository = self.getRepositoryMobileQfield() +"/"+ self.getNomLot()
        return lotMobileRepository

    def buildRepertoireLot(self):
        command = [self.getADB(), "shell", "mkdir", r'"%s"' % self.getLotRepositoryMobile()]
        self.execCmd(command)

    def getPathRetourTxt(self):
        pathretour = os.path.dirname(__file__) + "/modulesretour/repository/retour.txt"
        if not os.path.exists(pathretour):
            return False
        return pathretour

    def getPathLotTxt(self):
        pathretour = os.path.dirname(__file__) + "/repository/lot.txt"
        if not os.path.exists(pathretour):
            return False
        return pathretour

    def transfertLot(self, idlot):
        pathSrc = self.getPathLotTxt()
        if not pathSrc:
            print("retour not found")
            return False
        f = open(pathSrc, "w")
        f.write(idlot)
        f.close()

        command = [self.getADB(), "push", pathSrc, self.getLotRepositoryMobile().replace("\\", "/")]
        self.execCmd(command)
        return True

    def transfertRetour(self):
        pathSrc = self.getPathRetourTxt()
        if not pathSrc:
            print("retour not found")
            return False
        command = [self.getADB(), "push", pathSrc, self.getLotRepositoryMobile().replace("\\", "/")]
        self.execCmd(command)
        return True

    def transfertSqlite(self):
        sqlitefile = self.getSqliteFile()
        if not sqlitefile:
            return False

        if not os.path.exists(sqlitefile) or os.path.basename(sqlitefile) != "instances.db":
            return False

        if not self.isMobileConnected():
            self.openMessage("mobile not connected")
            return False

        bExist = self.calculUuidProject()
        if not bExist:
            return False

        pathDest = self.buildPathDestAndroidSqlite()
        self.sendInstancesSqlite(sqlitefile, pathDest)
        return True

    def isValidSqlite(self, file):
        if file[:9] == "instances":
            return True
        return False

    def sendInstancesSqlite(self, srcSqliteInstances, pathDest):
        dirs = os.listdir(os.path.dirname(srcSqliteInstances))
        for file in dirs:
            sqlitefile = os.path.join(os.path.dirname(srcSqliteInstances), file)
            if self.isValidSqlite(file) and os.path.isfile(sqlitefile):
                command = [self.getADB(), "push", sqlitefile, pathDest]
                self.execCmd(command)
                os.remove(sqlitefile)
        return True

    def transfertFiche(self):
        if not self.isMobileConnected():
            self.openMessage("mobile not connected")
            return False

        if not os.path.exists(self.getRepositorySrc()) or not os.path.isdir(self.getRepositorySrc()):
            self.openMessage("no repository")
            return False

        bExist = self.calculUuidProject()
        if not bExist:
            return False

        self.setRepositoryMobileFiche(self.buildPathDestAndroidSheet())

        aRepo = self.getListFiche()
        if len(aRepo) == 0:
            return False

        for repository in aRepo:
            pathSrc = os.path.join(self.getRepositorySrc(), repository)
            command = [self.getADB(), "push", pathSrc, self.getRepositoryMobileFiche()]
            self.execCmd(command)

        return True

    def rebootDevice(self):
        if self.isMobileConnected():
            command = [self.getADB(), "reboot"]
            self.execCmd(command)

    def isPathQFieldExist(self, lot):
        command = [self.getADB(), "shell", "ls", r'"%s/%s"' % (self.getRepositoryMobileQfield(), lot)]
        contents = self.execCmd(command)

        aContent = [ct.strip() for ct in contents.split("\n")]
        if "data.gpkg" in aContent:
            return True

        return False

    def transfertQGis(self, pathSrc):
        command = [self.getADB(), "pull", self.getRepositoryMobileQfield(), pathSrc]
        self.execCmd(command)
        return True

    def getLot2Display(self):
        command = [self.getADB(), "shell", "ls", r'"%s"' % self.getRepositoryMobileQfield()]
        contents = self.execCmd(command)

        lot = []
        aContent = [ct.strip() for ct in contents.split("\n")]
        for lot_name in aContent:
            if lot_name and self.isPathQFieldExist(lot_name):
                cmd = [self.getADB(), "shell", "cat", r'"%s/%s/%s"' % (self.getRepositoryMobileQfield(), lot_name, self.lot_file)]
                lot_id = self.execCmd(cmd)

                lot.append({
                    "name": lot_name,
                    "id_lot": lot_id
                })

        return lot

    def execCmd(self, command):
        # print("the commandline is ----> \n %s \n " % " ".join(command))
        proc = subprocess.run(command, shell=True, capture_output=True)
        return proc.stdout.decode("utf-8")

    def getADBPath(self):
        path = os.path.realpath(os.path.join(os.path.dirname(__file__), '../../libexterne/platform-tools/adb.exe'))
        return path

    def loadInstancesDbOnRepository(self, repository):
        from project.utils.util import Util
        oUtil = Util()
        bRes = self.calculUuidProject()
        if not bRes:
            return False, False
        pathMetadata = oUtil.formatPathAdb(os.path.join(self.pathkobo, self.getUuidProject(), "metadata/"))
        command = [self.getADB(), "shell", "ls", r'"%s"' % (pathMetadata)]
        contents = self.execCmd(command)

        aContent = [ct.strip() for ct in contents.split("\n")]

        formFiles = ""
        instanceFiles = ""
        for sqlitefiles in aContent:
            if sqlitefiles == "forms.db":
                formFiles = os.path.join(repository, sqlitefiles)

            if sqlitefiles == "instances.db":
                instanceFiles = os.path.join(repository, sqlitefiles)

            pathInstances = oUtil.formatPathAdb(os.path.join(pathMetadata, sqlitefiles))
            pathInstancesLocal = oUtil.formatPathAdb(os.path.join(repository, sqlitefiles))
            command = [self.getADB(), "pull", pathInstances, pathInstancesLocal]
            self.execCmd(command)

        return instanceFiles, formFiles

    def loadInstancesDbOnRepositoryOld(self, repository):
        from project.utils.util import Util
        oUtil = Util()
        bRes = self.calculUuidProject()
        if not bRes:
            return False, False
        pathInstances = oUtil.formatPathAdb(os.path.join(self.pathkobo, self.getUuidProject(), "metadata/instances.db"))
        pathInstancesLocal = oUtil.formatPathAdb(os.path.join(repository, "instances.db"))
        command = [self.getADB(), "pull", pathInstances, pathInstancesLocal]
        self.execCmd(command)

        pathForms = oUtil.formatPathAdb(os.path.join(self.pathkobo, self.getUuidProject(), "metadata/forms.db"))
        pathFormsLocal = oUtil.formatPathAdb(os.path.join(repository, "forms.db"))
        command = [self.getADB(), "pull", pathForms, pathFormsLocal]
        self.execCmd(command)

        return pathInstancesLocal, pathFormsLocal