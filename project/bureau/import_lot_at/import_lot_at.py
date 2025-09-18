# -*- coding: utf-8 -*-

import os
import platform
import shutil

from pathlib import Path

from qgis.core import Qgis as QGis
from qgis.utils import iface

from project.utils.csv import Csv
from project.utils.util import Util
from project.utils.ftp import FTP
from config import Config
from .tables_config import TablesConfig
from project.utils.location import Location


class ImportLotAT:
    
    lstTableDebug = ['parcelle_liasse']

    tableKoboFormData = 'kobo_form_data'
    tableParcelle = 'parcelle'
    tableParcelleLiasse = 'parcelle_liasse'
    tablekoboDocAttachment = 'kobo_doc_attachment'

    def __init__(self, parent, dirLot, bAll=True):
        self.parent = parent
        self.dirLot = dirLot
        self.bAll = bAll

        self.util = Util()
        self.config = Config()
        self.iface = iface

    def isAll(self):
        return self.bAll
    
    def getParent(self):
        return self.parent
    
    def getoDataImportLotAT(self):
        return self.getParent().oDataImportLotAT
    
    def getEntireLot(self):
        if self.getParent().rd_get_entire_lot.isChecked():
            return True
        
        return False
    
    def isTableKoboDocAttachment(self, table):
        return self.tablekoboDocAttachment == table
    
    def isTableKoboFormData(self, table):
        return self.tableKoboFormData == table
    
    def isTableParcelle(self, table):
        return self.tableParcelle == table
    
    def isTableParcelleLiasse(self, table):
        return self.tableParcelleLiasse == table
    
    def getDirLot(self):
        return self.dirLot
    
    def isDebug(self):
        return self.getParent().isDebug()
    
    def getTablesConfig(self):
        return self.dctTablesConfig

    def launch(self):
        if not self.initTablesConfig():
            return False
        
        oDataImportLotAT = self.getoDataImportLotAT()
        oDataImportLotAT.setAll(self.isAll())
        oDataImportLotAT.setTablesConfig(self.getTablesConfig())
        
        self.setLoadingCursor()

        lstTables = self.lstTableDebug if self.isDebug() else self.getTablesConfig().keys()
        for table in lstTables:
            pathCsv = os.path.join(self.getDirLot(), '{}.csv'.format(table))
            if not os.path.exists(pathCsv):
                continue
            
            lstData = self.getDataCsv(pathCsv)
            if not lstData:
                continue
            
            res, lstUpdatedPrimaryKey = self.saveData(table, lstData)
            if not res:
                break

            if self.isTableKoboDocAttachment(table):
                # print("TABLE: ",table)
                # print(lstData)
                res = self.copyAttachementFP(lstData)
            
            if self.isTableParcelle(table):
                # print("LSTDATA: ",lstData)
                self.markParcelleAsSend(lstData)
                res = self.copyAttachement(lstData, lstUpdatedPrimaryKey)
            elif self.isTableParcelleLiasse(table):
                res = self.copyLiasse(lstData, lstUpdatedPrimaryKey)

        if res and not self.isDebug():
            self.removeDirLot()

        lstTableDynamic = self.getListTableDynamic()
        if lstTableDynamic:
            for dctData in lstTableDynamic:
                self.createTableHistory(dctData['sys_tablename'])

        self.setNormalCursor()
        self.getParent().close()
        self.iface.messageBar().pushMessage(u"Lot importé", level=QGis.Success, duration=5) 

    def saveData(self, table, lstData):
        oDataImportLotAT = self.getoDataImportLotAT()
        return oDataImportLotAT.save(table, lstData)
    
    def createTableHistory(self, table):
        oDataImportLotAT = self.getoDataImportLotAT()
        return oDataImportLotAT.createTableHistory(table)

    def getDataCsv(self, pathCsv):
        oCsv = Csv() 
        return oCsv.read(pathCsv)
    
    def initTablesConfig(self):
        oTablesConfig = TablesConfig()
        dctData = oTablesConfig.get()
        if not dctData:
            return False

        dctData = self.mergeTablesConfigByTableSystem(dctData)
        
        if self.isBureau():
            dctData['sys_configuration_table'] = {
                "id_field": "id"
            }
        
        self.dctTablesConfig = dctData

        return True
    
    def mergeTablesConfigByTableSystem(self, dctTablesConfig):
        lstTableSystem = self.getListTableSystem()
        if not lstTableSystem:
            return dctTablesConfig
        
        for dctData in lstTableSystem:
            dctTablesConfig[dctData['table']] = {
                "id_field": dctData['pk']
            }

        return dctTablesConfig
    
    def getListTableSystem(self):
        oDataImportLotAT = self.getoDataImportLotAT()
        return oDataImportLotAT.getListTableSystem()
    
    def getListTableDynamic(self):
        oDataImportLotAT = self.getoDataImportLotAT()
        return oDataImportLotAT.getListTableDynamic()

    def copyAttachement(self, lstData, lstUpdatedPrimaryKey):
        lstFile = self.getListFileAttachement(lstData, lstUpdatedPrimaryKey)
        if not lstFile:
            return True
        
        return self.uploadFile(lstFile)
    
    def getIdentificationLot(self):
        return self.getParent().getIdentificationLot()
    
    def getTargetDirAttachements(self, rootAttachment):
        if not rootAttachment:
            return False
        
        sdata = self.getIdentificationLot()
        lstData = sdata.split('::')

        targetDir = '{}/{}/{}/attachments/'.format(
            lstData[0],
            lstData[1],
            rootAttachment
        )

        return targetDir
    
    def getParamsFtp(self):
        return self.config.getParamsFtpBureau() if self.isBureau() else self.config.getParamsFtpAtelier()
    
    def isUpdatedData(self, dctData, lstUpdatedPrimaryKey):
        if not lstUpdatedPrimaryKey:
            return False
        
        for dctPrimarykey in lstUpdatedPrimaryKey:
            dctSharedKey = {key: value for key, value in dctPrimarykey.items() if key in dctData and dctData[key] == value}
            if len(dctSharedKey) == len(dctPrimarykey):
                return True
        
        return False
    
    def getListFileAttachement(self, lstData, lstUpdatedPrimaryKey):
        lstDir = []

        for data in lstData:
            sourceDir = os.path.join(self.getDirLot(), 'attachements', data['id'])
            if not os.path.isdir(sourceDir):
                continue

            # if self.isUpdatedData(data, lstUpdatedPrimaryKey) and not self.isAll():
            #     continue
            
            for root, dirs, files in os.walk(sourceDir, topdown=True):
                for name in files:
                    srcFile = os.path.realpath(os.path.join(root, name))
                    srcFile = self.formatPath(srcFile)
                    if not os.path.exists(srcFile):
                        continue
                    
                    oPathSrcDir = Path(sourceDir)
                    oPathSrcFile = Path(srcFile)

                    lstPartsPathSrcDir = list(oPathSrcDir.parts)
                    lstPartsSrcFile = list(oPathSrcFile.parts)

                    lstPartsTargetFile = lstPartsSrcFile[len(lstPartsPathSrcDir):]

                    lstDir.append({
                        'source' : srcFile,
                        'target' : "/".join(lstPartsTargetFile)
                    })

        return lstDir
    
    def uploadFile(self, lstFile):
        oFt = FTP(self.getParamsFtp())
        return oFt.upload(lstFile)
    
    def removeDirLot(self):
        path = self.getDirLot().replace("/", "\\")
        modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
        shutil.rmtree(modified_path)

    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def isBureau(self):
        return self.config.isBureau()
    
    def getRootAttachment(self):
        pathCsv = os.path.join(self.getDirLot(), 'kobo_doc_attachment.csv')
        if not os.path.exists(pathCsv):
            return False 
        
        lstData = self.getDataCsv(pathCsv)
        if not lstData:
            return False
        
        mediaFile = lstData[0]['media_file']
        lstMediaFile = mediaFile.split('/')
        return lstMediaFile[0]

    def copyLiasse(self, lstData, lstUpdatedPrimaryKey):
        lstFile = self.getListFileLiasse(lstData, lstUpdatedPrimaryKey)
        if not lstFile:
            return True

        return self.uploadFile(lstFile)
    
    def getListFileLiasse(self, lstData, lstUpdatedPrimaryKey):
        lstFiles = []

        for data in lstData:
            pathFile = data['path_file'].strip().lstrip('\\').lstrip('/').replace('\\', '/')
            srcFile = os.path.join(self.getDirLot(), pathFile)
            if not os.path.exists(srcFile):
                continue
            
            if self.isUpdatedData(data, lstUpdatedPrimaryKey) and not self.isAll():
                continue

            lstFiles.append({
                'source' : srcFile,
                'target' : pathFile
            })
            
        return lstFiles
    
    def copyAttachementFP(self, lstData):
        lstFile = self.getListFileAttachementFP(lstData)
        # print("LST file FP: ",lstFile)
        if not lstFile:
            return True
        
        return self.uploadFile(lstFile)
    
    def formatPath(self, path):
        return self.util.formatPath(path)
    
    def getListFileAttachementFP(self, lstData):
        lstFiles = []

        for data in lstData:
           
            path_media = data['media_file']
            srcFile = os.path.realpath(os.path.join(self.getDirLot(), 'attachements', path_media))
            srcFile = self.formatPath(srcFile)

            if not os.path.exists(srcFile):
                continue

            lstFiles.append({
                'source' : srcFile,
                'target' : path_media
            })

        return lstFiles
    
    def markParcelleAsSend(self, lstData):
        if not lstData:
            return

        strLocation = "bureau" if self.isBureau() else "atelier"
        oLocation = Location(strLocation)

        for dctData in lstData:
            oLocation.update(dctData["id"])