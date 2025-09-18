# -*- coding: utf-8 -*-

import os
import json
import hashlib

from qgis.core import Qgis as QGis
from qgis.utils import iface

from datetime import datetime

from project.utils.csv import Csv
from project.utils.util import Util
from project.utils.ftp import FTP
from config import Config
from .tables_config import TablesConfig
from project.utils.location import Location


class ExportLot:

    lstTableDebug = ['parcelle_liasse']
    debug = False
    dirDebug = 'D:/test_export_geosif'

    tableKoboFormData = 'kobo_form_data'
    tableParcelleLiasse = 'parcelle_liasse'
    tableParcelle = 'parcelle'
    tablekoboDocAttachment = 'kobo_doc_attachment'

    def __init__(self, parent, dir):
        self.parent = parent
        self.dir = dir

        self.util = Util()
        self.config = Config()
        self.iface = iface

    def isTableKoboFormData(self, table):
        return self.tableKoboFormData == table

    def isTableKoboDocAttachment(self, table):
        return self.tablekoboDocAttachment == table

    def isTableParcelleLiasse(self, table):
        return self.tableParcelleLiasse == table

    def isTableParcelle(self, table):
        return self.tableParcelle == table

    def getoDataExportLot(self):
        return self.getParent().oDataExportLot

    def getParent(self):
        return self.parent

    def isDebug(self):
        return self.debug

    # def getBureau(self):
    #     tplBureau = self.getParent().getValueComboBureau()
    #     return tplBureau[1]

    def getBureau(self):
        return self.getParent().getBureauName()

    # def getCurrentTextComboBureau(self):
    #     return self.getParent().getCurrentTextComboBureau()

    def getCurrentTextComboBureau(self):
        return self.getParent().getBureauName()

    # def getCurrentTextComboLot(self):
    #     return self.getParent().getCurrentTextComboLot()

    def getCurrentTextComboLot(self):
        return self.getParent().getLotName()

    # def getLot(self):
    #     tplLot = self.getParent().getValueComboLot()
    #     return tplLot[1]

    def removeWhiteSpace(self, sentence):
        import re
        sentence = re.sub(r"\s+|\\|/", "", sentence, flags=re.UNICODE)
        return sentence

    def getLot(self):
        return self.getParent().getLotName()

    # def getIdLot(self):
    #     tplLot = self.getParent().getValueComboLot()
    #     return tplLot[0]

    def getIdLot(self):
        return self.getParent().getLotId()

    def getTablesConfig(self):
        return self.dctTablesConfig

    def getDestinationDir(self):
        return self.dirDebug if self.isDebug() else self.destinationDir

    def launch(self):
        if not self.initTablesConfig():
            print('no-tables-config')
            self.showError()
            return False

        if not self.createDestinationDir():
            print('create-dest-dir-failed')
            self.showError()
            return False

        oDataExportLot = self.getoDataExportLot()
        oDataExportLot.setTablesConfig(self.getTablesConfig())
        oDataExportLot.setIdLot(self.getIdLot())

        self.setLoadingCursor()

        self.writeLotIdentification()

        lstTables = self.lstTableDebug if self.isDebug() else self.getTablesConfig().keys()
        # print("lstTables: ",lstTables)
        for table in lstTables:
            # print("TABLEEEEE:",table)
            lstFields, lstData = oDataExportLot.getDataByTable(table)
            if self.isBureau():
                if self.isTableKoboFormData(table):
                    # lstDataFiche = oDataExportLot.getDataFiche()
                    lstDataFiche = oDataExportLot.getListDataFiche()
                    # print("LST DATA FICHE: ",lstDataFiche)
                    lstData.extend(lstDataFiche)

                if self.isTableKoboDocAttachment(table):
                    # lstDoc = oDataExportLot.getDataDocAttachment()
                    lstDoc = oDataExportLot.getListDataFiche(isDoc=True)
                    # print("LST DOCCC: ",lstDoc)
                    if lstDoc:
                        res = self.copyDocFiche(lstDoc)
                        # print("RES: ",res)
                        lstData.extend(lstDoc)

            # print("lstField: ",lstFields)
            # print("lstData: ",lstData)

            self.writeCsv(table, lstFields, lstData)

            if self.isTableParcelle(table):
                self.copyAttachement(lstData)
                self.markParcelleAsSend(lstData)
            elif self.isTableParcelleLiasse(table):
                self.copyLiasse(lstData)

        self.setNormalCursor()
        # self.getParent().close()
        # self.showSuccess()

    def writeCsv(self, table, lstFields, lstData):
        oCsv = Csv()
        oCsv.write(self.getPathCsv(table), lstFields, lstData)

    def getPathCsv(self, table):
        return os.path.join(self.getDestinationDir(), '{}.csv'.format(table))

    def getDir(self):
        return self.dir

    def initTablesConfig(self):
        oTablesConfig = TablesConfig()
        dctData = oTablesConfig.get()
        if not dctData:
            return False

        dctData = self.mergeTablesConfigByTableSystem(dctData)

        if self.isAtelier():
            dctData['sys_configuration_table'] = {
                "id_field": "id"
            }

        self.dctTablesConfig = dctData

        return True

    def getListTableSystem(self):
        oDataExportLot = self.getoDataExportLot()
        return oDataExportLot.getListTableSystem()

    def mergeTablesConfigByTableSystem(self, dctTablesConfig):
        lstTableSystem = self.getListTableSystem()
        if not lstTableSystem:
            return dctTablesConfig

        for dctData in lstTableSystem:
            dctTablesConfig[dctData['table']] = {
                "id_field": dctData['pk'],
                "foreign_keys_in": {
                    "table": "parcelle",
                    "fk_field": "id_parcelle"
                },
                "is_left_join": True,
                "where": "WHERE [lot] OR [lot_intersects]"
            }

        return dctTablesConfig

    def createDestinationDir(self):
        if self.isDebug():
            return True

        destDir = os.path.join(self.getDir(), self.createDirname())
        if not os.path.isdir(destDir):
            os.mkdir(destDir)
        bRes = os.path.isdir(destDir)
        if bRes:
            self.destinationDir = destDir
        return bRes

    def createDirname(self):
        return '{}_{}_{}'.format(
            self.getBureau(),
            self.removeWhiteSpace(self.getLot()),
            datetime.now().strftime('%d%m%Y_%H%M%S')
        )

    def setLoadingCursor(self):
        self.util.setLoadingCursor()

    def setNormalCursor(self):
        self.util.setNormalCursor()

    def copyAttachement(self, lstData):
        destDirAttachement = self.getDestinationDirAttachements()
        # print("destDirAttachement: ",destDirAttachement)
        if not destDirAttachement:
            print('no-dest-dir-attachements')
            return False

        lstDir = self.getListDirAttachement(lstData, destDirAttachement)
        # print("lstDir: ",lstDir)
        if not lstDir:
            return True

        return self.downloadData(lstDir)

    def copyDocFiche(self, lstData):
        destDirAttachement = self.getDestinationDirAttachements()
        # print("destDirAttachement: ",destDirAttachement)
        if not destDirAttachement:
            print('no-dest-dir-attachements')
            return False

        lstDir = self.getListDirAttachementFiche(lstData, destDirAttachement)
        # print("lstDir: ",lstDir)
        if not lstDir:
            return True

        return self.downloadDataFiche(lstDir)

    def downloadData(self, lstDir):
        oFTP = FTP(self.getParamsFtp())
        return oFTP.downloadFilesOfParcelles(lstDir)

    def downloadDataFiche(self, lstDir):
        oFTP = FTP(self.getParamsFtp())
        return oFTP.downloadFilesOfFiche(lstDir)

    def getListDirAttachement(self, lstData, destDirAttachement):
        lstDir = []

        for data in lstData:
            remotePath = '{}/{}/'.format(
                self.getCurrentTextComboBureau(),
                data['id']
            )

            destDir = os.path.join(destDirAttachement, data['id'])
            if not os.path.isdir(destDir):
                os.makedirs(destDir, exist_ok=True)

            lstDir.append({
                'remote': remotePath,
                'dest': destDir
            })

        return lstDir

    def getListDirAttachementFiche(self, lstData, destDirAttachement):
        lstDir = []

        for data in lstData:
            media_file = data['media_file']
            path_attachment = media_file.split('/')
            lst_path = path_attachment.pop()
            remote = "/"+"/".join(path_attachment)
            dest_attach = "/".join(path_attachment)

            destDir = os.path.join(destDirAttachement, dest_attach)
            if not os.path.isdir(destDir):
                os.makedirs(destDir, exist_ok=True)

            lstDir.append({
                'remote': remote,
                'dest': destDir
            })

        return lstDir

    def getDestinationDirAttachements(self):
        destDir = os.path.join(self.getDestinationDir(), 'attachements')
        if os.path.isdir(destDir):
            return destDir

        os.makedirs(destDir, exist_ok=True)
        return destDir if os.path.isdir(destDir) else False

    def getRootAttachment(self):
        pass

    def getParamsFtp(self):
        return self.config.getParamsFtpAtelier() if self.isAtelier() else self.config.getParamsFtpBureau()

    def writeLotIdentification(self):
        strIndetification = '{}::{}::{}'.format(
            self.getCurrentTextComboBureau(),
            self.getCurrentTextComboLot(),
            self.getIdLot()
        )

        with open(os.path.join(self.getDestinationDir(), 'lot_ident.txt'), 'w') as file:
            file.write(strIndetification)

    def isAtelier(self):
        return self.config.isAtelier()

    def isBureau(self):
        return self.config.isBureau()

    def showSuccess(self):
        if self.isAtelier():
            msg = u'Lot envoyé au bureau local.'
        else:
            msg = u"Lot envoyé à l'atelier."

        self.iface.messageBar().pushMessage(msg, level=QGis.Success, duration=5)

    def showError(self):
        self.iface.messageBar().pushMessage(
            u"Erreur lors de l'envoi du lot.", level=QGis.Critical, duration=5)

    def getDestinationDirLiasse(self):
        destDir = os.path.join(self.getDestinationDir(), 'liasse')
        if os.path.isdir(destDir):
            return destDir

        os.makedirs(destDir, exist_ok=True)
        return destDir if os.path.isdir(destDir) else False

    def copyLiasse(self, lstData):
        lstFiles = self.getListFilesLiasse(lstData)
        # print("lstFiles: ",lstFiles)
        if not lstFiles:
            return True

        return self.downloadFiles(lstFiles)

    def downloadFiles(self, lstFiles):
        oFTP = FTP(self.getParamsFtp())
        return oFTP.downloadFiles(lstFiles)

    def getListFilesLiasse(self, lstData):
        destDir = self.getDestinationDir()
        lstFiles = []

        for data in lstData:
            remoteFile = data['path_file'].strip().lstrip(
                '\\').lstrip('/').replace('\\', '/')
            destFile = os.path.join(destDir, remoteFile)

            os.makedirs(os.path.split(destFile)[0], exist_ok=True)

            lstFiles.append({
                'remote': remoteFile,
                'dest': destFile
            })

        return lstFiles

    def markParcelleAsSend(self, lstData):
        if not lstData:
            return

        strLocation = "atelier" if self.isBureau() else "bureau"
        oLocation = Location(strLocation)

        for dctData in lstData:
            oLocation.update(dctData["id"])
