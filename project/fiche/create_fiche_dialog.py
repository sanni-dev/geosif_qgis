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
import requests
import uuid

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDockWidget,
    QFileDialog,
    QMessageBox,
    QApplication
)
from qgis.utils import iface
from PyQt5.QtCore import Qt

from .filter import Filter
from .tables import Tables
from .create_lot_db import CreateLotDb
from .nom_lot_dialog import NomLotDialog
from project.utils.maptools import Maptools
from config import Config
import tempfile
import subprocess
from project.utils.util import Util
from project.utils.ftp import FTP
from .pdf import PDF
import ast

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'fiche', 'create_fiche_dialog.ui'))


class CreateFicheDialog(QDockWidget, FORM_CLASS):
    dlg_width = 700
    dlg_height = 650
    srv_upload = "liasse/upload"

    def __init__(self, parent=None):
        """Constructor."""
        super(CreateFicheDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)    

        self.db = CreateLotDb()
        # self.filter = Filter(self)
        self.tables = Tables(self)
        self.tmpDir = ''
        
        self.setSignal()
        
    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_create_lot.clicked.connect(self.onCreateLot)

        # self.filter.setSignal()
        self.tables.setSignal()

    def showDialog (self):
        # self.filter.initParams()
        self.tables.initParams()

        Maptools().showAllData()

        self.showDockWidget()

    def showDockWidget(self):
        iface.addDockWidget(Qt.TopDockWidgetArea, self)
        self.setFloating(True)

        geometry = self.geometry()
        x = geometry.x() + round(iface.mainWindow().width() / 2) - self.dlg_width
        y = round(iface.mainWindow().height() / 2) - round(self.dlg_height / 2)
        self.setGeometry(x, y, self.dlg_width, self.dlg_height)

    def closeEvent(self, event):
        self.db.getIface().actionPan().trigger()
        self.db.deleteHighlight()

    def onCreateLot(self):
        plot = self.tables.getParcelleLot()

        if len(plot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins une fiche dans la liste !",
                                QMessageBox.Ok)
            return

        # NomLotDialog(self).showDialog(plot)

        # print("FICHE: ",plot)

        for fiche in plot:
            lstParcelle, json = self.getListParcelle(fiche)

            if not lstParcelle:
                QMessageBox.warning(self, "Erreur",
                                "La fiche ne contient pas aucune parcelle !",
                                QMessageBox.Ok)
                return
            
            # print("LST PARCELLE: ",lstParcelle)
            dctResVerify = self.verifyIfParcelleExistInDB(lstParcelle)

            if len(dctResVerify['notExist']) > 0:
                mes = "Le(s) parcelle(s) "+", ".join(dctResVerify['notExist'])+" n'exist(ent) pas dans la base de données \n On ne pourra pas faire la génération de fiche"
                QMessageBox.warning(self, "Erreur",
                                mes,
                                QMessageBox.Ok)
                # return
            
            if len(dctResVerify['exist']) > 0:
                lst_parc = dctResVerify['exist']
                # print("On va générer une fiche: ",lst_parc)
                # GET DATA LIASSE DYNAMIC
                # dataLiasse = self.getDataLiasse(fiche)
                # GET DATA LIASSE FIX
                dataLiasse = self.getDataLiasseFP()
    
                if dataLiasse:
                    # print("DATA LIASSE: ",dataLiasse)
                    self.generatePdf(lst_parc, dataLiasse, fiche, json)
                else:
                    mes = "La fiche de présence n'existe pas encore dans la gestion des liasses \n On ne pourra pas faire la génération de pdf"
                    QMessageBox.warning(self, "Erreur",
                                    mes,
                                    QMessageBox.Ok)
                    return


    def getListParcelle(self, id_fiche):
        return self.db.getListParcelleInFiche(id_fiche)
    
    def verifyIfParcelleExistInDB(self, lstParcelle):
        return self.db.verifyIfParcelleExist(lstParcelle)
    
    def getDataLiasse(self, fiche):
        return self.db.getDataLiasse(fiche)
    
    def getDataLiasseFP(self):
        return self.db.getDataLiasseFP()
    
    def getBackendUrl(self):
        url_be = Config().getBackendUrl()
        url = url_be if url_be.endswith("/") else "%s/" % url_be
        return "%s%s" % (url, self.srv_upload)
    
    def getUserName(self):
        user_name = Config().getUserName()
        if not user_name:
            user_name = "user mode dev"
        return user_name
    
    def getCommandGenerateCf(self):
        path = os.path.join(Config().getPluginDir(), 'command', 'generate_fiche.txt')

        if not os.path.exists(path):
            return False
        
        try:
            with open(path, 'r') as file:
                content = file.read()
        except Exception as e:
            print(e)
            return False
        
        return content.replace('[dest_dir]', self.getTempDir())
    
    def setTempDir(self):
        self.tmpDir =  tempfile.mkdtemp()

    def getTempDir(self):
        return self.tmpDir
    
    def execCmd(self, command):
        proc = subprocess.run(command, shell=True, capture_output=True)
        return proc.stdout.decode("utf-8").strip()
    
    def getDateToday(self):
        return Util().getDateToday()
    
    def getStatutLiasseEdite(self):
        return self.db.getStatutLiasseByType('edite')
    
    def getListDocAttachment(self, koboformdata_id):
        return self.db.getListDocAttachment(koboformdata_id)
    
    def createDir(self, dir):
        os.makedirs(dir, exist_ok=True)
        return os.path.isdir(dir) 
    
    def getParamsFtpBureau(self):
        return Config().getParamsFtpBureau()
    
    def downloadFile(self, lstDir):
        if not lstDir:
            return True
        
        try:
            oFTP = FTP(self.getParamsFtpBureau())
            # print("GO FTP DOWNLOAD")
            return oFTP.download(lstDir)
        except Exception as e:
            print(e)
            return False
    
    # def createTemporaryDir(self):
    #     dirname = uuid.uuid4().hex
        
    #     dir = '{}/{}'.format(
    #         self.getTemporaryDir(),
    #         dirname
    #     )

    #     os.makedirs(dir, exist_ok=True)
    #     return dir if os.path.isdir(dir) else False
    
    def getInfoDirAttachement(self, media_file):
        path_attachment = media_file.split('/')
        lst_path = path_attachment.pop()
        # print("lst_paht: ",lst_path)
        remote = "/"+"/".join(path_attachment)

        destDir =  '{}/{}'.format(
            self.getTempDir(),
            "/".join(path_attachment)
        )

        if not self.createDir(destDir):
            print('create dir %s failed' % destDir)
            return False

        return {
            "remote":remote,
            "dest":destDir
        }
    
    def getListFileToUpload(self, lstDir):
        lstFiles = []
        
        for dctDir in lstDir:
            srcDir = dctDir['dest']

            for file in os.listdir(srcDir):
                # print("file/ ",file)
                srcFile = os.path.join(srcDir, file)
                if os.path.isdir(srcFile):
                    continue
                
                lstFiles.append({
                    'name': file,
                    'source' : srcFile
                }) 
        
        return lstFiles
    
    def makePdf(self, data, koboformdata_id, directory, lstAttachment):
        pdf = PDF()
        pdf.alias_nb_pages()
        pdf.add_page()
        pdf.set_font('Times', '', 12)

        for key, value in data.items():
            # print("type: ", type(value))
            if type(value) is str:
                pdf.cell(0, 10, key+' : '+value, 0, 1)
            elif type(value) is list:
                for elt in value:
                    for k, v in elt.items():
                        pdf.cell(0, 10, k+' : '+v, 0, 1)
            else:
                pdf.cell(0, 10, key+' : null', 0, 1)

        for attachment in lstAttachment:
            pdf.cell(0, 10, attachment['name'], 0, 1)
            pdf.image(attachment['source'], h=40, w=80)

        file = os.path.join(directory, "{}.pdf".format(koboformdata_id))

        try:
            pdf.output(file)
            return file
        except:
            return False
        
    
    def generatePdf(self, lstParcelle, liasse, koboformdata_id, json):
        self.setTempDir()
        url_upload = self.getBackendUrl()
        lstDir = []

        id_parcelle = ",".join(lstParcelle)

        params = {
                'id_parcelle': id_parcelle,
                'id_liasse': liasse['id'],
                "date_debut": self.getDateToday(),
                'multi_parcelles': 'true',
                'user_name': self.getUserName(),
                'statut': self.getStatutLiasseEdite()
            }
        # print(json)
        

        # initCommand = self.getCommandGenerateCf()

        # if not initCommand:
        #     QMessageBox.warning(self, "Erreur",
        #                         "La commande pour générer la fiche n'est pas trouvé !",
        #                         QMessageBox.Ok)
        #     return
        
        # command_id = initCommand.replace("[id_parcelle]", koboformdata_id)
        # command_json = command_id.replace('[json]', '"{}"'.format(json))

        lstAttachment = self.getListDocAttachment(koboformdata_id)
        # print(lstAttachment)
        if lstAttachment:
            for attachment in lstAttachment:
                dctDir = self.getInfoDirAttachement(attachment['media_file'])
                if dctDir not in lstDir:
                    lstDir.append(dctDir) 

        if lstDir:
            # print("LST DIR: ",lstDir)
            if not self.downloadFile(lstDir):
                return False
            lstFiles = self.getListFileToUpload(lstDir)
            # print("LST FIEL: ",lstFiles)
            # command = command_json.replace('[list_attachment]','"{}"'.format(lstFiles))
            res = self.makePdf(json, koboformdata_id, self.getTempDir(),lstFiles)
        else:
            # command = command_json.replace('[list_attachment]','[]')
            res = self.makePdf(json, koboformdata_id, self.getTempDir(), [])

    
        # print(command)
        # res = self.execCmd(command)

        # print("RES: ",res)

        if not res:
            QMessageBox.warning(self, "Erreur",
                                "Erreur lors de la génération de fiche pdf",
                                QMessageBox.Ok)
            return
        

        file_upload = open(res, 'rb')
        file = {'fichier': file_upload}
        response = requests.post(url_upload, files=file, data=params)
        file_upload.close()

        if response.status_code != 200:
            QMessageBox.warning(None, "Erreur", f'Erreur lors de l\'enregistrement! Erreur {response.status_code}', QMessageBox.Ok)
            return False
        
        self.close()

