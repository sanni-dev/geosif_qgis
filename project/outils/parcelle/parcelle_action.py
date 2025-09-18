# -*- coding: utf-8 -*-
"""
/***************************************************************************
 physicalPlanning
                                 A QGIS plugin
 physicalPlanning
                              -------------------
        begin                : 2017-05-16
        git sha              : $Format:%H$
        copyright            : (C) 2017 by geofit
        email                : g.davoine@geofit.fr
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
from os.path import (
    expanduser
)

import tempfile

from project.utils.db import Db
from project.utils.sheet import Sheet
from config import Config
from project.cf.print import RegistrePrint
from .dlg_open_form import OpenFormDialog
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog
)
from qgis.PyQt.QtWidgets import QMessageBox
import requests
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtCore import Qt, QUrl

from qgis.utils import iface
from qgis.core import Qgis

class ParcelleAction :
    srv_findPathCF = "liasse/findPathCF"
    srv_downloadCF = "liasse/downloadCF"

    def __init__(self, outilsDockwidget, pointXYclick):
        self.outilsDockwidget = outilsDockwidget
        self.pointXYclick = pointXYclick
        self.db = Db()
        self.sheet = Sheet()
        self.conf = Config()

    def buildGeomPoint(self, pointXYclick):
        strPoint = "POINT(%s %s)" % (pointXYclick.x(), pointXYclick.y())
        geom = """ st_geomfromtext('%s', %s) """ % (strPoint, self.conf.getSrid())
        return geom

    def findParcelle(self):
        geomPoint = self.buildGeomPoint(self.pointXYclick)
        sql = """
            SELECT 
                id 
            FROM parcelle p 
            WHERE st_contains(p.geom, %s)
            LIMIT 1
        """ % geomPoint

        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False

        return res

    def isMultipleResult(self, res):
        return len(res) > 1

    def getDir(self):
        return os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF")
    
    def getUrlToFindPathCF(self):
        url_back = self.conf.getBackendUrl()
        url = url_back if url_back.endswith("/") else "%s/" % url_back
        return "%s%s" % (url, self.srv_findPathCF)
    
    def getUrlToDownloadCF(self):
        url_back = self.conf.getBackendUrl()
        url = url_back if url_back.endswith("/") else "%s/" % url_back
        return "%s%s" % (url, self.srv_downloadCF)

    def findCF(self, par_id, bVerifyExists=True):
        dir = self.getDir()
        pdfNameCf = str(par_id)+".pdf"

        filePath = os.path.join(
            dir,
            self.geosif.CF_DIR,
            pdfNameCf
        )

        if bVerifyExists is False :
            return filePath

        if os.path.isfile(filePath) is False:
            print("CF %s not found" % filePath)
            return False

        return filePath
    
    def findPathCF(self, id_parcelle):
        service_find_path = self.getUrlToFindPathCF()
        params = {
            'id_parcelle': id_parcelle
        }
        
        response = requests.post(service_find_path, data=params)
        # print("RESP: ", response)

        if response.status_code != 200:
            return {
                'success': False,
                'msg': 'Fichier liasse non trouvé sur le serveur. Veuillez contacter un responsable.'
            }
        
        # print("JSON: ",response.json())
        
        resp_json = response.json()

        if not resp_json['success']:
            # print(resp_json['msg'])
            return {
                'success' : False,
                'msg': resp_json['msg']
            }
        
        return {
            'success': True,
            'path': resp_json['filepath'],
            'name': resp_json['filename']
        }
    
    def downloadCF(self, path, name):
        service_download_cf = self.getUrlToDownloadCF()
        params = {
            'path': path,
            'name': name
        }
        # print("TEMP: ", tempfile.mkdtemp())

        response = requests.get(service_download_cf, params=params, allow_redirects=True)

        if response.status_code != 200:
            QMessageBox.warning(None, "Erreur",
                                'Fichier liasse non trouvé sur le serveur. Veuillez contacter un responsable.', QMessageBox.Ok)
            return False
        # print("resp down: ",response.content)

        filename = os.path.join(tempfile.mkdtemp(), name)
        open(filename, 'wb').write(response.content)

        QDesktopServices.openUrl(QUrl(QUrl("file:///%s" % filename)))

        

    def openCF(self):
        res = self.findParcelle()
        if res is False :
            return False
        
        # if self.isMultipleResult(res):
        #     self.openWinChoice(self, res)
        #     return False
        
        id_parcelle = res[0]['id']
        real_path = self.findPathCF(id_parcelle)

        if not real_path['success']:
            mes = real_path['msg']
            QMessageBox.warning(None, "Erreur", mes, QMessageBox.Ok)
            return False
        
        # print("REAL PATH: ",real_path['path'])
        self.downloadCF(real_path['path'], real_path['name'])

    def findFormData(self, id_parcelle):
        sql = """
            SELECT DISTINCT
                            k.id as id_form, k.id_parcelle, ke.title as title
                        FROM kobo_form_data k
                        INNER JOIN kobo_form_empty ke ON k.kobo_form_empty_id = ke.id
                        WHERE k.id_parcelle = '{0}' 
            UNION
            SELECT DISTINCT
                k.id as id_form, k.id_parcelle, ke.title as title
            FROM kobo_form_data k
            cross join lateral json_array_elements ( json->'code_barre/parcelle' ) as j 
            INNER JOIN kobo_form_empty ke ON k.kobo_form_empty_id = ke.id
            where k.id_parcelle is null and (
                j->>'code_barre/parcelle/liste/code_id_txt' = '{0}'
                OR j->>'code_barre/parcelle/liste/code_id' = '{0}'
            )
            ORDER BY title DESC
        """.format(id_parcelle)

        res = self.db.selectAsArray(sql)

        if res is False or len(res) == 0:
            return False

        return res
    
    def openAndCloseFormDialog(self, dialog, data):
        self.sheet.openSheet(data['id_form'])
        dialog.close()

    def openSheet(self):
        self.oOpenForm = OpenFormDialog(self)
        res = self.findParcelle()
        if res is False:
            return False

        id_parcelle = res[0]["id"]

        data = self.findFormData(id_parcelle)
        if data is False:
            return False
        
        if len(data) > 1:
            self.oOpenForm.showDialog()
            self.oOpenForm.loadForms(data)
        else:
            self.sheet.openSheet(data[0]['id_form'])

    def openPdfCF(self, pathCF):
        if os.path.isfile(pathCF) is False :
            return False

        filename = os.path.realpath(pathCF)
        os.startfile(filename)
    

    def generateCF(self):
        res = self.findParcelle()
        # print("res findParc: ",res)
        if res is False :
            return False
        
        id_parcelle = res[0]["id"]
        res_koboId = self.getKoboFormDataId(id_parcelle)
        if res_koboId is False:
            return False
        
        kobo_form_data_id = res_koboId[0]["id"]
        res[0]["kobo_form_data_id"] = kobo_form_data_id

        if self.checkParcelleCF(id_parcelle):
            # print("lets go generate CF")
            self.goToCreateCF(res)
        else:
            # print("parcelle déjà généré un CF")
            mes = "Le certificat foncier de cette parcelle "+id_parcelle+"\n a déjà été généré. Voulez vous l'ouvrir ?"
            # QMessageBox.information(None, "Succès", mes, QMessageBox.Ok)
            reply = QMessageBox.question(None, 'Confirmation',
                                                mes,
                                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                real_path = self.findPathCF(id_parcelle)

                if not real_path['success']:
                    mes = real_path['msg']
                    QMessageBox.warning(None, "Erreur", mes, QMessageBox.Ok)
                    return False
                
                # print("REAL PATH GEN: ",real_path['path'])
                self.downloadCF(real_path['path'], real_path['name'])
        

    def openWinChoice(self, res):
        pass

    def checkParcelleCF(self, id_parcelle):
        sql = """
            SELECT 
                numero_cf
            FROM certificat_foncier
            WHERE id_parcelle = '%s'
        """ % id_parcelle
        # print(sql)

        res = self.db.selectAsArray(sql)

        # print("res check: ",res)

        if len(res) == 0: # parcelle n'est pas encore généré un CF
            return True
        else:
            return False
        
    def getKoboFormDataId(self,id_parcelle):
        sql = """
            SELECT 
                id
            FROM kobo_form_data
            WHERE id_parcelle = '%s'
        """ % id_parcelle
        # print(sql)

        res = self.db.selectAsArray(sql)

        # print("res kobo: ",res)

        if res is False or len(res) == 0:
            return False

        return res
        
    def goToCreateCF(self, parcelle):
        check = False
        oQFileDialog = QFileDialog()
        oQFileDialog.setFileMode(QFileDialog.DirectoryOnly)    
        oQFileDialog.setLabelText(QFileDialog.Accept, "Exporter")
        oQFileDialog.setWindowTitle(u"Choisissez le répertoire de destination")
        oQFileDialog.setDirectory(expanduser("~"))
        isValidate = oQFileDialog.exec_()

        if not isValidate:
            return 
        
        dir = oQFileDialog.directory().absolutePath()

        oRegistrePrint = RegistrePrint(self)
        oRegistrePrint.setDirExport(dir)
        oRegistrePrint.execPrint(check, parcelle)