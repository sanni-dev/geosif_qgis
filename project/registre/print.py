# -*- coding: utf-8 -*-
import os 
import subprocess
import requests

from pathlib import Path
from shutil import copy

from qgis.core import (
    Qgis
)

from PyQt5.QtCore import (
    Qt
)
from PyQt5.QtWidgets import (
    QApplication
)
from qgis.utils import iface

from .dialog_progress_bar import DialogProgressBar
from .print_registre.data import RegistrePrintData
from config import Config
from project.utils.util import Util

class RegistrePrint:
    
    nbreCfParRegistre = 100
    msgDuration = 5
    urlUploadLiasse = "liasse/upload"

    def __init__(self, parent=None):
        self.parent = parent
        self.data = RegistrePrintData()
        self.iface = iface
        self.config = Config()
        self.util = Util()

    def getBackEndUrl(self):
        return "{}{}".format(self.config.getBackendUrl(), self.urlUploadLiasse) 
    
    def getSelectedParcelle(self):
        return self.parent.getSelectedParcelle()
    
    def getParent(self):
        return self.parent

    def getStartNumero (self):
        parent  = self.getParent()
        return int(parent.getValueLineEdit(parent.start_num))
    
    def getPluginDir(self):
        return self.getParent().parent.plugin_dir

    def setDirExport(self, dirExport):
        self.dirExport = dirExport 
    
    def getDirExport(self):
        return self.dirExport 

    def getCommandGenerateCf(self):
        path = os.path.join(self.getPluginDir(), 'command', 'generate_registre.txt')
        if not os.path.exists(path):
            return False
        
        try:
            with open(path, 'r') as file:
                content = file.read()
        except Exception as e:
            print(e)
            return False
        
        return content.replace('[dest_dir]', self.getDirExport())

    def execCmd(self, command):
        proc = subprocess.run(command, shell=True, capture_output=True)
        return proc.stdout.decode("utf-8").strip()
    
    def execPrint(self):
        initCommand = self.getCommandGenerateCf()
        if not initCommand:
            self.showMessage(u"Erreur lors de l'export du registre. (Initiale commande)", True)
            return 
        
        idCertifie = self.data.getIdStatusCertifie()
        if not idCertifie:
            self.showMessage(u"Erreur lors de l'export du registre. (Status)", True)
            return
        
        idLiasse = self.getIdLiasseCF()
        if not idLiasse:
            self.showMessage(u"Erreur lors de l'export du registre. (Liasse)", True)
            return

        lstParcelle = self.getSelectedParcelle() 
        total = len(lstParcelle)

        oDialogProgressBar = DialogProgressBar()

        self.setLoadingCursor()
        
        bRes = True
        message = "Registre exporté avec succès."

        for i, dctParcelle in enumerate(lstParcelle):
            idParcelle = dctParcelle['id']
            command = initCommand.replace("[id_parcelle]", idParcelle)
            res = self.execCmd(command)
            # res ='D:/dataGeosif/doc_generee/registre.pdf'
            
            if not res:
                bRes = False
                message = "commande {}".format(idParcelle)
                break

            # if not self.manageBdd({
            #     'kobo_form_data_status_id_certifie' : idCertifie,
            #     'kobo_form_data_id': dctParcelle['kobo_form_data_id'],
            #     'id_parcelle' : idParcelle,
            #     'numero' : self.getNumeroCf(idParcelle)
            # }):
            #     bRes = False
            #     message = "Bdd {}".format(idParcelle)
            #     break
            # print(res)
            if not self.saveLiasse({
                'id_parcelle' : idParcelle,
                'id_liasse' : idLiasse,
                'path_file' : res
            }):
                bRes = False
                message = "upload {}".format(idParcelle)
                break

            oDialogProgressBar.updateProgress(i + 1, total)
        
        oDialogProgressBar.close()
        self.closeDialogRegistre()

        self.setNormalCursor()

        if not bRes:
            message = "Erreur lors de l'export du registre.({})".format(message)

        self.showMessage(message, not bRes)
    
    def getIdLiasseCF(self):
        return self.data.getIdLiasseCF() 

    def saveLiasse(self, dctData):
        backend_url = self.getBackEndUrl()
        params = {
            'id_parcelle': dctData['id_parcelle'],
            'id_liasse': dctData['id_liasse'],
            'date_debut': self.getDateToday(),
            'statut': self.data.getStatutLiasseEdite(),
            'multi_parcelles': False
        }
        file = {'fichier': open(dctData['path_file'], 'rb')}

        response = requests.post(backend_url, files=file, data=params)

        if response.status_code != 200:
            return False

        return True

    def getNumeroCf(self, idParcelle):
        return idParcelle

    # def print(self):
    #     lstParcelle = self.getSelectedParcelle()
    #     if not lstParcelle:
    #         self.showMessage(u"Pas de données.", True)
    #         return False

    #     self.setLoadingCursor()

    #     total = len(lstParcelle)        
    #     lastIndice = total - 1
    #     nbreCurCf = 0 
    #     bOk = True
    #     nbreCfParRegistre = self.getNombreCfParRegistre()
        
    #     idCertifie = self.data.getIdStatusCertifie()
    #     if not idCertifie:
    #         self.setNormalCursor()
    #         self.showMessage(u"Erreur lors de l'export du registre.", True)
    #         print('Bdd (kobo_form_data_status)')
    #         return

    #     pdfPageDeGarde, error = self.buildPageDeGarde()
    #     if not pdfPageDeGarde:
    #         self.setNormalCursor()
    #         self.showMessage(u"Erreur lors de l'export du registre.", True)
    #         print(error)
    #         return

    #     lstPdfRegistre = [{
    #         "file": pdfPageDeGarde,
    #         "id" : "",
    #         "num" : 0
    #     }]

    #     lstPdfCf = []

    #     self.oCfPrint.setExportDir(self.getDirExport())
    #     self.oCfPrint.initLaunch() 

    #     oDialogProgressBar = DialogProgressBar()

    #     num = self.getStartNumero() 
        
    #     for i, dctData in enumerate(lstCf):
    #         dctData['num'] = num

    #         dctParcelle = {
    #             "parcelle" : dctData['main_geom_id']
    #         }
            
    #         self.oCfPrint.createLayerProprio(dctParcelle)
            
    #         self.oCfPrint.setRegistre(True)
    #         dctCfReg = self.buildCf(i, dctData)

    #         self.oCfPrint.setRegistre(False)
    #         pdfCf = self.oCfPrint.generateCfRegistre(dctData)

    #         self.oCfPrint.resetMap(dctParcelle)

    #         if not (dctCfReg and pdfCf):
    #             bOk = False
    #             break

    #         lstPdfRegistre.append({
    #             "file": dctCfReg['pdf'],
    #             "id" : dctData['main_geom_id'],
    #             "num" : num
    #         })
            
    #         self.saveOnDataRepository(dctCfReg['pdf'], dctData['main_geom_id'])
            
    #         self.manageBdd({
    #             'kobo_form_data_status_id_certifie' : idCertifie,
    #             'kobo_form_data_id': dctData['id_cf'],
    #             'main_geom_id' : dctData['main_geom_id'],
    #             'numero' : dctCfReg['numero']
    #         })

    #         lstPdfCf.append({
    #             "file": pdfCf,
    #             "id" : dctData['main_geom_id'],
    #             "num" : num
    #         })

    #         num += 1 
    #         nbreCurCf += 1 
    #         bNewPdf = (nbreCurCf == nbreCfParRegistre)

    #         if  i == lastIndice or bNewPdf:
    #             self.mergePdf(lstPdfRegistre, True)
    #             self.mergePdf(lstPdfCf, False)

    #         if bNewPdf:
    #             nbreCurCf = 0 
    #             lstPdfRegistre = [{
    #                 "file": pdfPageDeGarde,
    #                 "id" : ""
    #             }]

    #             lstPdfCf = []

    #         oDialogProgressBar.updateProgress(i + 1, total)

    #     os.remove(pdfPageDeGarde)
    #     self.oCfPrint.endLaunch()
    #     self.setNormalCursor()
    #     self.closeDialog() 

    #     if bOk:
    #         self.showMessage(u"Registre exporté avec succès.")
    #     else:
    #         self.showMessage(u"Erreur lors de l'export du registre.", True)
    #         print(error)

    def buildPageDeGarde(self):
        oPrintPageDeGarde = PrintPageDeGarde()
        oPrintPageDeGarde.setDefaultValue(self.getDefaultValue())
        oPrintPageDeGarde.setDirExport(self.getDirExport())
        return (oPrintPageDeGarde.build(), oPrintPageDeGarde.getError())
    
    def buildCf(self, indice, dctData):
        oPrintCf = PrintCf()
        oPrintCf.setDefaultValue(self.getDefaultValue())
        oPrintCf.setDirExport(self.getDirExport())
        oPrintCf.setData(dctData)
        oPrintCf.setoCfPrint(self.oCfPrint)
        oPrintCf.setPdfFilename("%s.pdf" % indice)
        pdf = oPrintCf.build()
        if not pdf:
            print(oPrintCf.getError())
            return False

        return {
            'pdf': pdf,
            'numero': oPrintCf.getNumero()
        }
    
    def mergePdf(self, lstPdf, bRegistre):
        from PyPDF2 import PdfFileMerger, PdfFileReader

        # Call the PdfFileMerger
        mergedObject = PdfFileMerger()

        # I had 116 files in the folder that had to be merged into a single document
        # Loop through all of them and append their pages
        for dctPdf in lstPdf :
            mergedObject.append(PdfFileReader(dctPdf['file'], 'rb'))

        # Write all the files into a file which is named as shown below
        namePdf = "REGISTRE-%s-%s.pdf" % (lstPdf[1]['num'], lstPdf[-1]['num']) if bRegistre else "CF-%s-%s.pdf" % (lstPdf[0]['num'], lstPdf[-1]['num'])
        fileRes = os.path.join(
            self.getDirExport(),
            namePdf
        )
        
        mergedObject.write(fileRes) 

        i = 0 

        for dctPdf in lstPdf :
            if i == 0 and bRegistre:
                i += 1
                continue

            i += 1
            
            if os.path.exists(dctPdf['file']):
                os.remove(dctPdf['file'])

    def setLoadingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
    
    def setNormalCursor(self):
        QApplication.restoreOverrideCursor()
    
    def getIface(self):
        return self.iface

    def showMessage(self, msg, bError=False):
        level = Qgis.Critical if bError else Qgis.Success
        self.getIface().messageBar().pushMessage(msg,  level=level, duration=self.msgDuration)

    def getKeyValue(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() else ""

    def getConfig(self):
        return self.dctCongif
    
    def getNombreCfParRegistre(self):
        dctCongif = self.getConfig()
        nbreCf = self.getKeyValue(dctCongif, 'nombre_cf')
        return int(nbreCf) if nbreCf else self.nbreCfParRegistre
    
    def setDefaultValue(self, dctDefaultValues):
        self.dctDefaultValues = dctDefaultValues
    
    def getDefaultValue(self):
        return self.dctDefaultValues
    
    def closeDialogRegistre(self):
        if self.parent is None:
            return 
        
        self.parent.close()
    
    def saveOnDataRepository(self, srcPdf, nameDest):
        if os.path.isfile(srcPdf) is False :
            return False

        dir = os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF")
        folderDest = os.path.join(
            dir,
            self.geosif.REGISTRE_DIR
        )

        if Path(folderDest).is_dir() is False :
            Path(folderDest).mkdir(parents=True, exist_ok=True)

        destPdf = os.path.join(folderDest, '%s.pdf' % nameDest)

        copy(srcPdf, destPdf)
    
    def manageBdd(self, dctData):
        return self.data.manageBdd(dctData)

    def getDateToday(self):
        return self.util.getDateToday()