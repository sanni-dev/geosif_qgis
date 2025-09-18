# -*- coding: utf-8 -*-

import os
import uuid
import shutil
import tempfile
import json
import platform

from qgis.core import Qgis as QGis
from qgis.utils import iface

from PyQt5 import uic, QtWidgets
from PyQt5.QtWidgets import QDialog

from project.utils.util import Util
from project.utils.db import Db
from config import Config

from .bureau.data import DataBureau
from .kobo.data import DataKobo
from .tables_config import TablesConfig
from project.transfert.sendonmobile import SendingProtocole
from project.transfert.qfield2pg import QField2Pg
from project.utils.maptools import Maptools
from .fiche.data import DataFiche
from .fiche_bureau.data import FicheBureau
from project.utils.ftp import FTP
from .dialog_progress_bar import DialogProgressBar

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'ui', 'bureau', 'import_lot_terrain', 'import_lot_terrain_dialog.ui'))


class ImportLotTerrainDialog(QDialog, FORM_CLASS):

    nbrDataByLot = 10

    lstTablesDebug = ['logger_instance']
    debug = False

    def __init__(self):
        super(ImportLotTerrainDialog, self).__init__()
        self.setupUi(self)
        
        self.util = Util()
        self.db = None
        self.config = Config()
        self.iface = iface
        self.maptools = Maptools()

        self.setSignal()
        
        self.totalData = 0

        self.dctTablesMatchOldNewId = {} ;
        self.dctIdsToDelete = {}

    def isDebug(self):
        return self.debug

    def isOpenLot(self):
        return self.chkOpenLot.isChecked()
    
    def getNbrDataByLot(self):
        return self.nbrDataByLot
    
    def setTotalData(self, total):
        self.totalData = total
    
    def getTotalData(self):
        return self.totalData
    
    def setSignal(self):
        self.btn_import.clicked.connect(self.onImport)
        # self.btn_import.clicked.connect(self.onImportFiche) 
        self.btn_cancel.clicked.connect(self.close)
    
    def initDbKobo(self):
        # if self.db:
        #     self.db.closeConnection()

        self.db = Db(True) 
    
    def initDbBureau(self):
        # if self.db:
        #     self.db.closeConnection()

        self.db = Db()
    
    def getComboLot(self):
        return self.cmb_lot
    
    def getFieldResume(self):
        return self.resume
    
    def setResume(self, resume):
        self.getFieldResume().setText(resume)

    def getCode(self):
        self.initDbBureau()

        oDataBureau = DataBureau(self.db)
        return oDataBureau.getCode()

    def getListIdLotByCode(self, code):
        self.initDbKobo()

        oDataKobo = DataKobo(self.db)
        return oDataKobo.getListIdLotByCode(code)

    def show(self):
        super().show()

        self.initResume()
    
    def getDataComboLot(self):
        code = self.getCode()
        if not code:
            return []

        lstIds = self.getListIdLotByCode(code)
        if not lstIds:
            return []
        
        lstIds = [str(dt['id_lot']) for dt in lstIds]
        return self.getListLotByIds(lstIds)

    def getListLotByIds(self, lstIds):
        self.initDbBureau()

        oDataBureau = DataBureau(self.db)
        return oDataBureau.getListLotByIds(lstIds)
    
    def loadComboLot(self):
        self.loadCombo(
            self.getComboLot(),
            self.getDataComboLot()
        )

    def loadCombo(self, cmb, lstData):
        cmb.clear()
        cmb.addItem('', '')

        for i in range(len(lstData)):
            cmb.addItem(lstData[i]['label'], lstData[i]['id'])
            
        cmb.setCurrentIndex(0)
    
    def onChangeComboLot(self):
        idLot = self.util.getValueCmb(self.getComboLot())
        if not idLot:
            self.setResume('')
            return
        
        lstResume = self.getResumeByLot(idLot)
        self.setResume(self.formatResume(lstResume))
    
    def formatResume(self, lstResume):
        lstData = []
        total = 0  
        
        for dtResume in lstResume:
            lstData.append(
                '{} : {}'.format(
                    dtResume['title'],
                    dtResume['total']
                )
            )

            if 'bInfo' in dtResume and dtResume['bInfo']:
                if self.isImportQField():
                    total += 1
                continue
            
            total += int(dtResume['total'])
        
        self.setTotalData(total)

        return '<br />'.join(lstData)
    
    def getResumeByLot(self, idLot):
        self.initDbKobo()

        oDataKobo = DataKobo(self.db, idLot)
        lstData =  oDataKobo.getResumeByLot()

        lstData.append({
            'title': 'Données QField',
            'total': "oui" if self.isImportQField() else "non",
            'bInfo': True
        })

        return lstData

    def showMessage(self, msg=''):
        self.util.showMessage(msg)

    def onImport(self):
        total = self.getTotalData()
        if not total:
            self.showMessage('Aucunes données à importer.')
            return False
        
        self.totalSteps = 2
        self.steps = 0
        
        params_qfield = self.getParamsQfield()
        if self.isImportQField() and len(params_qfield['lot']) == 0:
            self.showMessage('Veuillez sélectionner au moins un lot à importer.')
            return False
        
        self.oDialogProgressBar = DialogProgressBar()
        
        lstIdLot = self.importQfield(params_qfield)
    
        if not self.initTablesConfig():
            print('no-config-table')
            self.oDialogProgressBar.close()
            self.showError()
            return False
        
        dctBureau = self.getInfoBureau()
        if not dctBureau:
            print('no-data-bureau')
            self.oDialogProgressBar.close()
            self.showError()
            return False
        
        tmpDir = self.createTemporaryDir()
        if not tmpDir:
            print('create-tmp-dir-failed')
            self.oDialogProgressBar.close()
            self.showError()
            return False
        
        rootAttachment = self.getRootAttachment()
        lstTables = self.lstTablesDebug if self.isDebug() else self.getTablesConfig().keys()
        bRes = True

        self.setLoadingCursor()

        self.oDialogProgressBar.setTitle('Import des données Kobo')

        totalTables = len(lstTables)
        compteur = 1
        self.steps += 1

        for table in lstTables:
            dctDatatbl = self.getConfigByTable(table)
            if not dctDatatbl:
                print('No config : {}'.format(table))
                self.oDialogProgressBar.updateProgress(compteur, totalTables, self.steps, self.totalSteps)
                compteur += 1
                continue

            lstData = self.getDataKobo(table, dctBureau['id'])
            if not lstData:
                print('no-data-from-{}'.format(table))
                self.oDialogProgressBar.updateProgress(compteur, totalTables, self.steps, self.totalSteps)
                compteur += 1
                continue
            
            bRes = self.saveDataInBureau(table, lstData, tmpDir, rootAttachment, dctBureau)
            if not bRes:
                print('save-data-failed-table-{}'.format(table))
                break
            
            self.addTablesMatchOldNewId(table, self.oDataBureau.getMatchOldNewId())
            self.addIdToDelete(table, self.oDataBureau.getListIdToDelete())

            self.oDialogProgressBar.updateProgress(compteur, totalTables, self.steps, self.totalSteps)
            compteur += 1
        
        bResImportFiche = self.onImportFiche()

        if bRes and self.dctIdsToDelete:
            self.deleteDataKobo(self.dctIdsToDelete)

        if not self.isDebug():
            self.removeDir(tmpDir)
      
        self.setNormalCursor()
        self.close()
        self.oDialogProgressBar.close()

        if bRes and bResImportFiche:
            self.showSuccess()
            self.showLot(lstIdLot)
        else:
            self.showError()

    def showSuccess(self):
        self.iface.messageBar().pushMessage(u"Lot importé.", level=QGis.Success, duration=5) 
    
    def showError(self):
        self.iface.messageBar().pushMessage(u"Erreur lors de l'import des données.", level=QGis.Critical, duration=5) 

    def addTablesMatchOldNewId(self, table, dctData):
        if not dctData:
            return
        
        if table not in self.dctTablesMatchOldNewId:
            self.dctTablesMatchOldNewId[table] = dctData
        else:
            dctDataTable = self.dctTablesMatchOldNewId[table]
            dctDataTable.update(dctData)

    def addIdToDelete(self, table, lstId):
        if not lstId:
            return 
        
        if table not in self.dctIdsToDelete:
            self.dctIdsToDelete[table] = lstId
        else:
            dctIdTable = self.dctIdsToDelete[table]

            for key, lstValues in lstId.items():
                lstCurIds = dctIdTable[key]

                lstCurIds.extend(lstValues)

    def getTablesMatchOldNewId(self):
        return self.dctTablesMatchOldNewId
    
    def getNombreSteps(self, total):
        nbrDataByLot = self.getNbrDataByLot()
        steps = int(total / nbrDataByLot)
        if (total % nbrDataByLot) != 0:
            steps += 1

        return steps

    def getTablesConfig(self):
        return self.dctTablesConfig
    
    def initTablesConfig(self):
        oTablesConfig = TablesConfig('tables.json')
        dctData = oTablesConfig.get()
        if not dctData:
            return False

        self.dctTablesConfig = dctData

        return True

    def getConfigByTable(self, table):
        dctData = self.getTablesConfig()
        return dctData[table] if table in dctData else False
    
    def getIdLot(self):
        return self.util.getValueCmb(self.getComboLot())
    
    def getDataKobo(self, table, idBureau):
        self.initDbKobo()

        oDataKobo = DataKobo(self.db, self.getTablesConfig())
        return oDataKobo.get(table, idBureau)
    
    def saveDataInBureau(self, table, lstData, tmpDir, rootAttachment, dctBureau):
        self.initDbBureau()

        self.oDataBureau = DataBureau(
            self.db, 
            self.getTablesConfig(), 
            self.getTablesMatchOldNewId(),
            tmpDir,
            rootAttachment,
            dctBureau,
        )
        return self.oDataBureau.save(table, lstData)

    def deleteDataKobo(self, dctData):
        self.initDbKobo()

        oDataKobo = DataKobo(self.db)
        return oDataKobo.deleteData(dctData)

    def setLoadingCursor(self):
        self.util.setLoadingCursor()
    
    def setNormalCursor(self):
        self.util.setNormalCursor()
    
    def getTemporaryDir(self):
        return self.config.getTemporaryDir()
    
    def createTemporaryDir(self):
        dirname = uuid.uuid4().hex
        
        dir = '{}/{}'.format(
            self.getTemporaryDir(),
            dirname
        )

        os.makedirs(dir, exist_ok=True)
        return dir if os.path.isdir(dir) else False

    def removeDir(self, dir):
        path = dir.replace("/", "\\")
        modified_path = r'\\?\ '.strip() + path if platform.system() == "Windows" else path
        shutil.rmtree(modified_path)
    
    def getRootAttachment(self):
        self.initDbKobo()

        oDataKobo = DataKobo(self.db)
        return oDataKobo.getRootAttachment()
    
    def getAdbPath(self):
        return iface.property('geosifv2/adb_path')
    
    def isImportQField(self):
        sp = SendingProtocole()
        sp.setADB(os.path.join(self.getAdbPath(), 'adb.exe')) 

        return sp.isMobileConnected() #and sp.isPathQFieldExist()

    def importQfield(self, params_qfield):
        if not self.isImportQField() or len(params_qfield["lot"]) == 0:
            return False
        
        self.oDialogProgressBar.setTitle('Import des données QField')
        self.totalSteps += 1
        self.steps += 1
        
        path_gpkg = tempfile.mkdtemp()

        sp = SendingProtocole()
        sp.setADB(os.path.join(self.getAdbPath(), 'adb.exe'))
        sp.transfertQGis(path_gpkg)

        path_gpkg = "%s/qfield" % path_gpkg

        qfield2pg = QField2Pg(path_gpkg)
        id_lot = qfield2pg.save(params_qfield, self.updateProgressBar)
        
        qfield2pg.removePath()

        iface.mapCanvas().refreshAllLayers() 

        return id_lot
    
    def updateProgressBar(self, compteur, total):
        self.oDialogProgressBar.updateProgress(compteur, total, self.steps, self.totalSteps)

    def getCode(self):
        self.initDbBureau()

        oDataBureau = DataBureau(self.db)
        return oDataBureau.getCode()
    
    def getInfoBureau(self):
        self.initDbBureau()

        oDataBureau = DataBureau(self.db)
        return oDataBureau.getInfo()
    
    def getListParcelleByLot(self, idLot):
        self.initDbBureau()

        oDataBureau = DataBureau(self.db)
        return oDataBureau.getListParcelleByLot(idLot)
    
    def initResume(self):
        lstResume = self.getResume()
        self.setResume(self.formatResume(lstResume))

        if not self.isImportQField():
            self.widget_qfield_import.setEnabled(False)
        else:
            self.formatUILot()
    
    def getDataResume(self, idBureau):
        self.initDbKobo()
        oDataKobo = DataKobo(self.db)
        return oDataKobo.getResume(idBureau)

    def getResume(self):
        lstData = []
        
        lstData = self.getDataResume(self.getCode())
        if not lstData:
            lstData.append({
                'title': 'Données Kobo',
                'total': 0
            })

        lstData.append({
            'title': 'Données QField',
            'total': "oui" if self.isImportQField() else "non",
            'bInfo': True
        })

        return lstData
    
    def openLot(self, id_lot):
        if not id_lot:
            return
        
        layerLot = self.maptools.getLayerFromTable('lot')  
        if not layerLot:
            return
        
        iface.vectorLayerTools().stopEditing(layerLot, False)
        self.maptools.openLot(id_lot)
    
    def showLot(self, id_lot):
        if self.isOpenLot():
            self.openLot(id_lot)
            return
        
        self.showAllData()
    
    def showAllData(self):
        self.maptools.removeFilters()

    def getListLot(self):
        sp = SendingProtocole()
        sp.setADB(os.path.join(self.getAdbPath(), 'adb.exe'))

        return sp.getLot2Display()

    def formatUILot(self):
        list_lot = self.getListLot()

        for idx, dt in enumerate(list_lot):
            self.createCheckBoxWidget(idx, dt)

    def createCheckBoxWidget(self, pos, data):
        checkBox = QtWidgets.QCheckBox(self.widget_list_lots)
        checkBox.setText(data["name"])
        checkBox.data = data
        self.list_lots_grid_layout.addWidget(checkBox, pos, 0, 1, 1)

    def getParamsQfield(self):
        data = {
            "only_insert" : self.only_insert_true.isChecked(),
            "lot" : []
        }

        for widget in self.widget_list_lots.children():
            if widget.metaObject().className() == "QCheckBox" and widget.isChecked():
                data["lot"].append(widget.data)

        return data
    
    ########### IMPORT FICHE ########################    
    def onImportFiche(self):
        # lstFiche = []

        # if self.getListFiches():
        #     filePath = os.path.join(self.config.getDirConfig(), 'list_fiche.txt')
        #     with open(filePath) as f:
        #         for line in f:
        #             line = line.replace('\n','')
        #             line = line.replace(',','')
        #             lstFiche.append(line)
        
        self.steps += 1
        
        data = self.getDataFiche()
    
        if not data: 
            self.oDialogProgressBar.updateProgress(1, 1, self.steps, self.totalSteps)
            return False
        else:
            lstFiche = data['fiches']
            
            totalFiche = len(lstFiche)
            compteur = 1

            for fiche_name in lstFiche:
                lstFicheId = self.getLoggerXFormId(fiche_name)
                if lstFicheId:
                    ficheId = lstFicheId[0]['id']
                    self.importData(ficheId, fiche_name)
                
                self.oDialogProgressBar.updateProgress(compteur, totalFiche, self.steps, self.totalSteps)
                compteur += 1

            return True
    
        
    
    def getListFiche(self):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        return oDataFiche.getListFiche()
    
    def getListFiches(self):
        return self.config.getListFiches()

    def getListLoggerXForm(self):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        return oDataFiche.getListLoggerXForm()
    
    def getFilename(self):
        return "fiche.json"

    def getRealPath(self):
        return os.path.join(os.path.dirname(__file__), 'repository', self.getFilename())
    
    def getDataFiche(self):
        realpath = self.getRealPath()
        if not os.path.exists(realpath):
            print('file-config-not-found')
            return False
        
        try:
            with open(realpath) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return False

        return dctData
    
    def getLoggerXFormId(self, title):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        return oDataFiche.getLoggerXFormId(title)
    
    def getDataFromLoggerXForm(self, title):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        return oDataFiche.getDataFromLoggerXForm(title)
    
    # def returnSqlToCreateKoboFormEmptyandId(self, title):
    #     lstDataLXF = self.getDataFromLoggerXForm(title)
    #     # print("DATA LXF: ",lstDataLXF)
    #     self.initDbBureau()

    #     oDataFicheBureau = FicheBureau(self.db)
    #     return oDataFicheBureau.returnSqlToCreateKoboFormEmptyandId(lstDataLXF[0])
    
    def createSqlAndReturnId(self, table, data, id=None, dir=None):
        self.initDbBureau()

        oDataFicheBureau = FicheBureau(self.db)
        return oDataFicheBureau.createSqlAndReturnId(table, data, id, dir)
    
    def returnSqlToCreateKoboFormEmptyandId(self, title):
        lstDataLXF = self.getDataFromLoggerXForm(title)
        return self.createSqlAndReturnId('kobo_form_empty',lstDataLXF[0])
    
    
    def getKoboFormEmptyIdAndCreateSql(self, title):
        self.initDbBureau()

        oDataFicheBureau = FicheBureau(self.db)
        res = oDataFicheBureau.getKoboFormEmptyId(title)
        # print("RES ID KFE: ",res)

        if res:
            kfe_id = res[0]['id']
            sql = ''
        else:
            # create and get id
            sql, kfe_id = self.returnSqlToCreateKoboFormEmptyandId(title)

        return sql, kfe_id
    
    def getKoboFormDataIdAndCreateSql(self, kfe_id, dataLI):
        return self.createSqlAndReturnId('kobo_form_data', dataLI, kfe_id)
    
    def getDataFromLoggerAttachment(self,id_logger_instance):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        return oDataFiche.getDataFromLoggerAttachment(id_logger_instance)
    
    def getKoboDocAttachmentIdAndCreateSql(self, kfd_id, dataLA, dirname):
        return self.createSqlAndReturnId('kobo_doc_attachment', dataLA, kfd_id, dirname)
    
    def createDir(self, dir):
        os.makedirs(dir, exist_ok=True)
        return os.path.isdir(dir) 
    
    def getInfoDirAttachement(self, media_file, uuid_dir):
        path_attachment = media_file.split('/')
        lst_path = path_attachment.pop()
        # print("lst_paht: ",lst_path)
        remote = "/"+"/".join(path_attachment)

        destDir =  '{}/{}'.format(
            self.getTemporaryDir(),
            "/".join(path_attachment)
        )

        if not self.createDir(destDir):
            print('create dir %s failed' % destDir)
            return False

        return {
            "remote":remote,
            "dest":destDir,
            "uuid":uuid_dir
        }

    def executeSql(self, sql):
        self.initDbBureau()

        oDataFicheBureau = FicheBureau(self.db)
        return oDataFicheBureau.executeSql(sql)
    
    def copyAttachments(self, lstDir):
        if not self.downloadFile(lstDir):
            return False
        
        return self.uploadFile(lstDir)
    
    def getParamsFtpKobo(self):
        return self.config.getParamsFtpKobo()
    
    def downloadFile(self, lstDir):
        if not lstDir:
            return True
        
        try:
            oFTP = FTP(self.getParamsFtpKobo())
            # print("GO FTP DOWNLOAD")
            return oFTP.download(lstDir)
        except Exception as e:
            print(e)
            return False
        
    def uploadFile(self, lstDir):
        lstFiles = self.getListFileToUpload(lstDir)
        # print("LST FILES UPL: ",lstFiles)
        if not lstFiles:
            return True
        
        oFTP = FTP(
            self.getParamsFtpBureau()
        )
        # print("GO FTP UPLOAD")
        return oFTP.upload(lstFiles)
        # return True
    
    def getListFileToUpload(self, lstDir):
        lstFiles = []
        
        for dctDir in lstDir:
            srcDir = dctDir['dest']

            for file in os.listdir(srcDir):
                srcFile = os.path.join(srcDir, file)
                if os.path.isdir(srcFile):
                    continue
                
                lstFiles.append({
                    'source' : srcFile,
                    'target' : '{}/{}/{}'.format(
                        dctDir['uuid'],
                        dctDir['remote'],
                        file
                    )
                }) 
        
        return lstFiles
    
    def getParamsFtpBureau(self):
        return self.config.getParamsFtpBureau()
    
    def deleteDataFiche(self, lstIds):
        dctIdDelete = {}
        lstTables = ["logger_instance","logger_attachment"]

        for table in lstTables:
            dctIdDelete[table] = {'id':lstIds}

        if dctIdDelete:
            self.initDbKobo()

            oDataFiche = DataFiche(self.db)
            return oDataFiche.deleteData(dctIdDelete)
        
        return False


    def importData(self, idFiche, FicheName):
        self.initDbKobo()

        oDataFiche = DataFiche(self.db)
        dataLoggerInstance = oDataFiche.getDataFromLoggerInstance(idFiche)
        # print("data logger instance: ",dataLoggerInstance)

        sql, kfe_id =  self.getKoboFormEmptyIdAndCreateSql(FicheName)
        # print("SQL: ",sql)
        lstDir = []
        lstIds = []

        if dataLoggerInstance:
            lstIds.append(idFiche)
            for dataLI in dataLoggerInstance:
                new_sql, kfd_id = self.getKoboFormDataIdAndCreateSql(kfe_id, dataLI)
                # print("KOBOFORMDATAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")
                # print("kobo_id: ",kfd_id)
                sql += new_sql
                lstIds.append(dataLI['id'])

                dataLoggerAttachment = self.getDataFromLoggerAttachment(dataLI['id'])
                # print("DATA ATTACH: ",dataLoggerAttachment)
                if dataLoggerAttachment:
                    dirname = uuid.uuid4().hex

                    for dataLA in dataLoggerAttachment:
                        new_sql_LA, kda_id = self.getKoboDocAttachmentIdAndCreateSql(kfd_id, dataLA, dirname)
                        sql += new_sql_LA
                        lstIds.append(dataLA['id'])

                        dctDir = self.getInfoDirAttachement(dataLA['media_file'],dirname)
                        if dctDir not in lstDir:
                            lstDir.append(dctDir) 
                    
                
        # print("LST DIR: ",lstDir)
        if sql:
            if self.executeSql(sql):
                # print("SQL INSERT SUCCESS!!!")
                if lstDir:
                    bres_copy = self.copyAttachments(lstDir)
                    # print("COPY: ",bres_copy)
                    if bres_copy:
                        for dctDir in lstDir:
                            if os.path.isdir(dctDir['dest']):
                                self.removeDir(dctDir['dest'])
                            # print("deleted dir: ",dctDir['dest'])
                if lstIds:
                    bres_delete = self.deleteDataFiche(lstIds)
                    # print("DEL: ",bres_delete)
                
