# -*- coding: utf-8 -*-
import os
import subprocess
import requests

from pathlib import Path
from shutil import copy

from qgis.core import (
    Qgis, QgsProject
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
from project.utils.db import Db
from .print_cf.PrintPdf import PrintPdf
from project.utils.maptools import Maptools


class RegistrePrint:

    nbreCfParRegistre = 100
    msgDuration = 5
    urlUploadLiasse = "liasse/upload"
    layerNameCF = "CF"
    layerNameVoisinCF = "CF-VOISIN"

    def __init__(self, parent=None):
        self.list_parcelle_ids = []
        self.parent = parent
        self.data = RegistrePrintData()
        self.iface = iface
        self.config = Config()
        self.util = Util()
        self.maptools = Maptools()
        self.db = Db()

    def getBackEndUrl(self):
        return "{}{}".format(self.config.getBackendUrl(), self.urlUploadLiasse)

    def getSelectedParcelle(self):
        return self.parent.getSelectedParcelle()

    def getParent(self):
        return self.parent

    def getStartNumero(self):
        parent = self.getParent()
        return int(parent.getValueLineEdit(parent.start_num))

    def getPluginDir(self):
        return self.getParent().parent.plugin_dir

    def setDirExport(self, dirExport):
        self.dirExport = dirExport

    def getDirExport(self):
        return self.dirExport

    def setDebutFinName(self, name):
        self.debutFinName = name

    def getDebutFinName(self):
        return self.debutFinName

    def getCommandGenerateCf(self, check=True):
        if check:
            path = os.path.join(self.getPluginDir(),
                                'command', 'generate_cf.txt')
        else:
            path = os.path.join(self.config.getPluginDir(),
                                'command', 'generate_cf.txt')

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

    def isGenerateUnitChecked(self):
        return self.getParent().rd_cf_unite.isChecked()

    def getPdfsToMerge(self):
        id_parcelles = self.getStoredIds()

        nbrCfToMerge = self.config.getNbPdfToMerge()

        grouped_ids = [id_parcelles[i:i+nbrCfToMerge]
                       for i in range(0, len(id_parcelles), nbrCfToMerge)]

        results = []

        for group in grouped_ids:
            group_result = []
            for id_parcelle in group:
                group_result.append(id_parcelle)
            results.append(group_result)

        return results

    def getListParcelleDebutFin(self):
        pdf_groups = self.getPdfsToMerge()
        lstParc = []

        for pdf_group in pdf_groups:
            # for pdf in pdf_group:
            if pdf_group[0] == pdf_group[-1]:
                lstParc.append({
                    'debut': pdf_group[0]
                })
            else:
                lstParc.append({
                    'debut': pdf_group[0],
                    'fin': pdf_group[-1]
                })

        return lstParc

    def mergePdfs(self, bRP):
        from PyPDF2 import PdfMerger, PdfReader

        path_export = self.getDirExport()
        pdf_groups = self.getPdfsToMerge()
        # print("PDF GROUPS: ",pdf_groups)
        pageblanche_to_merge = os.path.join(path_export, 'pageBlanche.pdf')

        for pdf_group in pdf_groups:
            oMerger = PdfMerger()
            pdfs_to_merge = []

            if bRP:
                # print("PATH DEBUT FIN: ",self.getDebutFinName())
                if pdf_group[0] == pdf_group[-1]:
                    path_debut_fin = os.path.join(
                        path_export, '{}_PageGarde.pdf'.format(pdf_group[0]))
                else:
                    path_debut_fin = os.path.join(
                        path_export, '{}_{}_PageGarde.pdf'.format(pdf_group[0], pdf_group[-1]))
                # path_debut_fin = os.path.join(path_export, self.getDebutFinName())
                if not os.path.exists(path_debut_fin):
                    print('Fichier page de garde rp introuvable')
                    return False
                pdfs_to_merge.append(path_debut_fin)

            for pdf in pdf_group:
                if bRP:
                    pdf_filename = pdf + '_RP.pdf'
                else:
                    pdf_filename = pdf + '_CF.pdf'
                path_pdf_to_merge = os.path.join(path_export, pdf_filename)

                if not os.path.exists(path_pdf_to_merge):
                    print('Fichier Cf ou Rp introuvable')
                    return False

                pdfs_to_merge.append(path_pdf_to_merge)

            if pdfs_to_merge:
                # print("pdfs_to_merge: ",pdfs_to_merge)
                # if bRP:
                #     # print("PATH DEBUT FIN: ",self.getDebutFinName())
                #     if pdf_group[0] == pdf_group[-1]:
                #         path_debut_fin = os.path.join(path_export, '{}_PageGarde.pdf'.format(pdf_group[0]))
                #     else:
                #         path_debut_fin = os.path.join(path_export, '{}_{}_PageGarde.pdf'.format(pdf_group[0], pdf_group[-1]))
                #     # path_debut_fin = os.path.join(path_export, self.getDebutFinName())
                #     if not os.path.exists(path_debut_fin):
                #         print('Fichier page de garde rp introuvable')
                #         return False
                #     pdfs_to_merge.append(path_debut_fin)

                for pdf_to_merge in pdfs_to_merge:
                    if not bRP:
                        file = open(pdf_to_merge, 'rb')
                        _pdfReader = PdfReader(file)
                        totalPages = _pdfReader.pages
                        # print(f"Total Pages: {len(totalPages)}")
                        # print(len(totalPages) % 2)

                        if len(totalPages) % 2 == 1:
                            oMerger.append(pdf_to_merge)
                            if os.path.exists(pageblanche_to_merge):
                                oMerger.append(pageblanche_to_merge)
                        else:
                            oMerger.append(pdf_to_merge)

                        file.close()
                    else:
                        oMerger.append(pdf_to_merge)

                output_folder = os.path.join(path_export)
                if not os.path.exists(output_folder):
                    os.makedirs(output_folder)

                if pdf_group[0] == pdf_group[-1]:
                    output_filename = f"{pdf_group[0]}.pdf"
                    if bRP:
                        output_filename = f"RP_{pdf_group[0]}.pdf"
                else:
                    output_filename = f"{pdf_group[0]}_to_{pdf_group[-1]}.pdf"
                    if bRP:
                        output_filename = f"{pdf_group[0]}_to_{pdf_group[-1]}_RP.pdf"
                # print("output_filename: ",output_filename)
                path_export_merged = os.path.join(
                    output_folder, output_filename)

                oMerger.write(path_export_merged)
                oMerger.close()

            if bRP:
                if pdf_group[0] == pdf_group[-1]:
                    path_debut_fin_rm = os.path.join(
                        path_export, '{}_PageGarde.pdf'.format(pdf_group[0]))
                else:
                    path_debut_fin_rm = os.path.join(
                        path_export, '{}_{}_PageGarde.pdf'.format(pdf_group[0], pdf_group[-1]))
                if os.path.isfile(path_debut_fin_rm):
                    os.remove(path_debut_fin_rm)

        self.removeFiles(path_export, self.list_parcelle_ids, bRP)
        # self.list_parcelle_ids = []
        self.removePageBlanche(pageblanche_to_merge)
        return True

    def removeFiles(self, file_path, files_to_remove, bRP):
        for file in files_to_remove:
            if bRP:
                file_name = file + '_RP.pdf'
            else:
                file_name = file + '_CF.pdf'
            path_file_to_remove = os.path.join(file_path, file_name)
            if os.path.isfile(path_file_to_remove):
                os.remove(path_file_to_remove)

        # if bRP:
        #     path_debut_fin_remove = os.path.join(file_path, self.getDebutFinName())
        #     if os.path.isfile(path_debut_fin_remove):
        #         os.remove(path_debut_fin_remove)

    def removePageBlanche(self, pageBlanche):
        if os.path.isfile(pageBlanche):
            os.remove(pageBlanche)

    def storeIds(self, id_parcelle):
        self.list_parcelle_ids.append(id_parcelle)

    def getStoredIds(self):
        return self.list_parcelle_ids

    def loadQgsForCf(self):
        qgs_file_path = self.config.getQgisForCf()

        if not qgs_file_path:
            print('Aucun fichier qgis')
            return False

        project = QgsProject.instance()

        if not project.read(qgs_file_path):
            print('Erreur lors du chargement map Cf')
            return False

        return project

    def findQgsFile(self, directory):
        filename = "geosifv2.qgs"
        qgs_file_path = os.path.join(directory, filename)

        if os.path.isfile(qgs_file_path):
            return os.path.join(directory, filename)

        return None

    def loadInitialQgis(self):
        initial_qgis_directory = self.config.getProjectPath()

        qgs_file = self.findQgsFile(initial_qgis_directory)
        if qgs_file is None:
            print("Le fichier n'existe pas")
            return False

        project = QgsProject.instance()

        if not project.read(qgs_file):
            print('Erreur lors de la lecture du fichier qgs initial')
            return False

        self.maptools.showAllData()

        return True

    def applyFilterOnLayer(self, layer, id_parcelle, isEqual=True):
        if isEqual:
            expression = f"id = '{id_parcelle}'"
        else:
            expression = f"id != '{id_parcelle}'"

        if layer.setSubsetString(expression):
            return True
        return False

    def getLayer(self, project, layer_name):
        current_layer = None

        for layer in project.mapLayers().values():
            if layer.name() == layer_name:
                current_layer = layer

        if not current_layer:
            return False

        return current_layer

    def drawAndZoomOnLayer(self, id_parcelle, project):

        if not project:
            print('Le project est introuvable')
            return False

        cf_layer = self.getLayer(project, self.layerNameCF)
        if not cf_layer:
            print('Couches CF inexistante')
            return False

        if not self.applyFilterOnLayer(cf_layer, id_parcelle):
            print("Erreur lors de l'application du filtre")
            return False

        cf_voisin_layer = self.getLayer(project, self.layerNameVoisinCF)
        if not cf_voisin_layer:
            print('Couches CF-VOISIN inexistante')
            return False

        if not self.applyFilterOnLayer(cf_voisin_layer, id_parcelle, False):
            print("Erreur lors de l'application du filtre")
            return False

        if not self.data.zoomToSelection(id_parcelle):
            print('Erreur de zoom sur parcelle')
            return False

        res = self.printPdf(id_parcelle)

        if not res:
            print('Erreur lors de la génération du CF')
            return False

        self.storeIds(id_parcelle)

        # result = {
        #     "num_cf": num_cf,
        #     "res": res
        # }

        return res

    def calculNumCfByNumStart(self, idParcelle, num_sequentiel):
        code_entite = self.data.getCodeEntiteByParcelle(idParcelle)

        if not code_entite:
            return False

        num_certificat = code_entite + '-KT-' + str(num_sequentiel)

        return num_certificat

    def getNumCf(self, id_parcelle):
        sql = """
            SELECT numero_cf FROM public.certificat_foncier WHERE id_parcelle = '{0}' 
        """.format(id_parcelle)

        res = self.db.selectAsArray(sql)
        if not res or len(res) == 0:
            return ""
        return res[0]['numero_cf']

    def execPrint(self, check=False, parcelles=None):
        idCertifie = self.data.getIdStatusCertifie()
        if not idCertifie:
            self.showMessage(
                u"Erreur lors de l'export du registre. (Status)", True)
            return

        idLiasse = self.getIdLiasseCF()
        if not idLiasse:
            self.showMessage(
                u"Erreur lors de l'export du registre. (Liasse)", True)
            return

        idLiasseRP = self.getIdLiasseRP()
        if not idLiasseRP:
            self.showMessage(
                u"Erreur lors de l'export du registre. (Liasse)", True)
            return

        if check:
            lstParcelle = self.getSelectedParcelle()
            # lstParcelle = [{'id':'01014094700035', 'kobo_form_data_id':'0101412'}]
            total = len(lstParcelle)

            oDialogProgressBar = DialogProgressBar()

            self.setLoadingCursor()
        else:
            lstParcelle = parcelles

        bRes = True
        message = "CF exporté avec succès."

        num_sequentiel = int(self.parent.start_num.text())

        # by dna, boucle for pre-calculate num-cf for having neighbour on maps
        for i, dctParcelle in enumerate(lstParcelle):

            idParcelle = dctParcelle['id']

            num_cf = self.calculNumCfByNumStart(idParcelle, num_sequentiel)
            if not num_cf:
                bRes = False
                message = 'Erreur lors de la génération du numéro CF'
                break

            if not self.manageBdd({
                'kobo_form_data_status_id_certifie': idCertifie,
                'kobo_form_data_id': dctParcelle['kobo_form_data_id'],
                'id_parcelle': idParcelle,
                'numero': num_cf
            }):
                bRes = False
                message = "Bdd {}".format(idParcelle)
                break

            num_sequentiel += 1
        # end pre-calculate

        project_cf = self.loadQgsForCf()

        for i, dctParcelle in enumerate(lstParcelle):
            # if not self.isModeDev():
            #     continue

            idParcelle = dctParcelle['id']

            res = self.drawAndZoomOnLayer(idParcelle, project_cf)

            if not res:
                bRes = False
                message = "generate pdf {}".format(idParcelle)
                break

            if not self.saveLiasse({
                'id_parcelle': idParcelle,
                'id_liasse': idLiasse,
                'path_file': res
            }):
                bRes = False
                message = "upload {}".format(idParcelle)
                break

            res_rp = self.printPdfRP(idParcelle, self.isGenerateUnitChecked())

            if not res_rp:
                bRes = False
                message = 'Erreur lors de la génération RP'
                break

            if not self.saveLiasse({
                'id_parcelle': idParcelle,
                'id_liasse': idLiasseRP,
                'path_file': res_rp
            }):
                bRes = False
                message = "upload {}".format(idParcelle)
                break

            if check:
                oDialogProgressBar.updateProgress(i + 1, total)

        if check:
            self.loadInitialQgis()

            if not self.isGenerateUnitChecked():
                pg = self.printPageBlanche()
                if not self.mergePdfs(False):
                    bRes = False
                    message = "Erreur fusion pdf"

                lst_parcelle_debut_fin = self.getListParcelleDebutFin()
                # print("DEBUT FIN PARCELLE: ",lst_parcelle_debut_fin)

                for id_parcelle_debut_fin in lst_parcelle_debut_fin:
                    res_fin = self.printDebutFinRP(id_parcelle_debut_fin)
                    if not res_fin:
                        bRes = False
                        message = 'Erreur lors de la génération page de garde et couverture de RP'

                if not self.mergePdfs(True):
                    bRes = False
                    message = "Erreur fusion pdf RP"

                self.list_parcelle_ids = []

            oDialogProgressBar.close()
            self.closeDialogRegistre()

        self.setNormalCursor()

        if not bRes:
            message = "Erreur lors de l'export du registre.({})".format(
                message)

        self.showMessage(message, not bRes)

    def getIdLiasseCF(self):
        return self.data.getIdLiasseCF()

    def getIdLiasseRP(self):
        return self.data.getIdLiasseRP()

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

    def setLoadingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)

    def setNormalCursor(self):
        QApplication.restoreOverrideCursor()

    def getIface(self):
        return self.iface

    def showMessage(self, msg, bError=False):
        level = Qgis.Critical if bError else Qgis.Success
        self.getIface().messageBar().pushMessage(
            msg,  level=level, duration=self.msgDuration)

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
        if os.path.isfile(srcPdf) is False:
            return False

        dir = os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF")
        folderDest = os.path.join(
            dir,
            self.geosif.REGISTRE_DIR
        )

        if Path(folderDest).is_dir() is False:
            Path(folderDest).mkdir(parents=True, exist_ok=True)

        destPdf = os.path.join(folderDest, '%s.pdf' % nameDest)

        copy(srcPdf, destPdf)

    def manageBdd(self, dctData):
        return self.data.manageBdd(dctData)

    def getDateToday(self):
        return self.util.getDateToday()

    def buildPathPdf(self, idParcelle):
        return os.path.join(self.getDirExport(), '{}_CF.pdf'.format(idParcelle))

    def printPdf(self, idParcelle):
        oPrintPdf = PrintPdf(self.buildPathPdf(idParcelle))
        oPrintPdf.createCanvas()
        oPrintPdf.drawPdfCf(idParcelle)
        return oPrintPdf.savePdf()

    def buildPathPageBlanche(self):
        return os.path.join(self.getDirExport(), 'pageBlanche.pdf')

    def printPageBlanche(self):
        oPrintPdf = PrintPdf(self.buildPathPageBlanche())
        oPrintPdf.createCanvas()
        oPrintPdf.drawPdfPageBlanche()
        return oPrintPdf.savePdf()

    def isModeDev(self):
        return self.config.getMode() == 'DEV'

    def buildPathPdfRP(self, idParcelle):
        return os.path.join(self.getDirExport(), '{}_RP.pdf'.format(idParcelle))

    def printPdfRP(self, idParcelle, bUnity):
        oPrintPdf = PrintPdf(self.buildPathPdfRP(idParcelle))
        oPrintPdf.createCanvasA3()
        oPrintPdf.drawPdfRp(idParcelle, bUnity=bUnity)
        return oPrintPdf.savePdf()

    def buildPathDebutFinRP(self, idParcelleDebutFin):
        if 'debut' in idParcelleDebutFin and 'fin' in idParcelleDebutFin:
            return os.path.join(self.getDirExport(), '{}_{}_PageGarde.pdf'.format(idParcelleDebutFin['debut'], idParcelleDebutFin['fin']))
        elif 'debut' in idParcelleDebutFin:
            return os.path.join(self.getDirExport(), '{}_PageGarde.pdf'.format(idParcelleDebutFin['debut']))

    def printDebutFinRP(self, idParcelleDebutFin):
        oPrintPdf = PrintPdf(self.buildPathDebutFinRP(idParcelleDebutFin))
        oPrintPdf.createCanvasA3()
        oPrintPdf.drawPdfDebutFinRp(idParcelleDebutFin)
        # self.setDebutFinName(self.buildPathDebutFinRP(idParcelleDebutFin))
        return oPrintPdf.savePdf()
