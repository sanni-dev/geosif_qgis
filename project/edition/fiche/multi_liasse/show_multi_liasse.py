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

from qgis.PyQt import uic, QtWidgets, QtCore
from qgis.PyQt.QtWidgets import QMessageBox, QGroupBox, QRadioButton, QVBoxLayout
from qgis.gui import QgsDateTimeEdit, QgsFileWidget

# from .edit_fiche_db import EditFicheDb
from .multi_liasse_db import MultiLiasseDb
from .filter import Filter
from .tables import Tables
from .liasse_filter import LiasseFilter

from project.utils.util import Util
from config import Config
import subprocess

pluginPath = os.path.split(os.path.dirname(__file__))[0]
WIDGET, BASE = uic.loadUiType(os.path.join(pluginPath, '..', '..', '..', 'ui', 'edition', 'liasse', 'fiche_dialog.ui'))

class ShowMultiLiasse(QtWidgets.QDialog, WIDGET):
    srv_upload = "liasse/upload"
    type_generate_id = 2
    type_generate_txt = "generate"
    file_generate = "repository/doc_generated.pdf"
    liasse_statut = []
    default_liasse_value = ''

    def __init__(self, liasse, parcelle_liasse, callback=None):
        """Constructor."""
        super(ShowMultiLiasse, self).__init__(None)
        self.setupUi(self)
        self.liasse = liasse
        self.parcelle_liasse = parcelle_liasse

        self.db = MultiLiasseDb()
        self.filter = Filter(self)
        self.tables = Tables(self, self.liasse, self.parcelle_liasse)
        self.liasse_filter = LiasseFilter(self)
        
        self.setSignal()
        
        self.util = Util()

        self.liasse_fields = []
       
        self.create_liasse = False
        
        
    def setSignal(self):
        self.filter.setSignal()
        self.tables.setSignal()

        self.getComboLiasse().currentIndexChanged.connect(self.onChangeComboLiasse)

        self.btn_cancel.clicked.connect(self.close)
        self.btn_save.clicked.connect(self.onSave)

    def showDialog(self):
        self.filter.initParams()
        self.tables.initParams()
        self.liasse_filter.initParams(self.default_liasse_value)

        # liasse_config = self.getLiasseConfig()
        # liasse_statut = self.getLiasseStatut()
        # print("liasse_config: ",liasse_config)
        # self.liasse_fields = []
        # if len(liasse_config) > 0:
        #     for ifld, cfg in enumerate(liasse_config):
        #         print("ifld: ",ifld)
        #         print("cfg: ", cfg)
        #         print("####################")
        #         if cfg["multi_parcelles"] == True:
        #             field = {
        #                 "alias": cfg["description"],
        #                 "field": cfg["id"],
        #                 "type": cfg["type"],
        #                 "required": cfg["require"],
        #                 "multi_parcelles":  cfg["multi_parcelles"],
        #                 "duree":  cfg["duree"]
        #             }

        #             fld = self.createLiasseWidget(field, ifld, liasse_statut)

        #             self.liasse_fields.append(fld)
        # else:
        #     self.liasse_gpbox.hide()

        self.show()

    

    def createLiasseWidget(self, data, pos, liasse_statut=None, default_value=None):
        parent_widget = self.liasse_gpbox
        gridLayout = self.liasseGridLayout

        widget_liasse = QtWidgets.QWidget(parent_widget)
        if self.create_liasse:
            # print("liasse_fields: ",self.liasse_fields)
            self.liasse_fields = []

            wi_name = self.liasse_gpbox.findChildren(QtWidgets.QWidget)
            for x in wi_name:
                x.deleteLater()
            
            lbl_name = self.liasse_gpbox.findChildren(QtWidgets.QLabel)
            for x in lbl_name:
                x.deleteLater()

            grid_name = self.liasse_gpbox.findChildren(QtWidgets.QGridLayout)
            for x in grid_name:
                x.removeWidget(widget_liasse)

            # self.liasseGridLayout.removeWidget(widget_liasse)
            gridLayout = self.liasseGridLayout
            widget_liasse = QtWidgets.QWidget(parent_widget)
           
        
        widget_liasse.required = data["required"]
        widget_liasse.field = data["field"]
        widget_liasse.label = data["alias"]
        widget_liasse.type = data["type"]
        widget_liasse.multiple = data["multi_parcelles"]
        widget_liasse.duree = data["duree"]
        horizontalLayout = QtWidgets.QGridLayout(widget_liasse)

        label = '%s : <span style="color:#ff0000;" >*</span>' % data["alias"] if data["required"] else '%s :' % data["alias"]
        file_lbl = QtWidgets.QLabel(widget_liasse)
        file_lbl.setText(label)
        horizontalLayout.addWidget(file_lbl, 0, 0, 1, 2)
        # file_lbl.deleteLater()

        date_deb_lbl = QtWidgets.QLabel(widget_liasse)
        date_deb_lbl.setText("Date de début :")
        horizontalLayout.addWidget(date_deb_lbl, 0, 2, 1, 1)

        date_fin_lbl = QtWidgets.QLabel(widget_liasse)
        date_fin_lbl.setText("Date de fin :")
        horizontalLayout.addWidget(date_fin_lbl, 0, 3, 1, 1)

        statut_lbl = QtWidgets.QLabel(widget_liasse)
        statut_lbl.setText("Statut :")
        horizontalLayout.addWidget(statut_lbl, 0, 4, 1, 1)

        widget_file_fld = QgsFileWidget(widget_liasse)
        widget_file_fld.setObjectName(data["field"])
        widget_file_fld.field = "file"
        widget_file_fld.setMinimumSize(QtCore.QSize(250, 0))

        if default_value and "file_basename" in default_value.keys():
            widget_file_fld.setFilePath(default_value["file_basename"])

        if int(data["type"]) == self.type_generate_id:
            widget_file_fld.setEnabled(False)

        horizontalLayout.addWidget(widget_file_fld, 1, 0, 1, 1)

        date_deb_fld = QgsDateTimeEdit(widget_liasse)
        date_deb_fld.setCalendarPopup(True)
        date_deb_fld.setDisplayFormat("dd/MM/yyyy")
        date_deb_fld.setMinimumSize(QtCore.QSize(130, 0))
        date_deb_fld.field = "date_debut"

        if default_value and "date_debut" in default_value.keys():
            date_deb_fld.setDateTime(QtCore.QDateTime.fromString(default_value["date_debut"], "dd/MM/yyyy"))
        else:
            date_deb_fld.clear()

        if data["duree"] == 0:
            date_deb_fld.setEnabled(False)

        horizontalLayout.addWidget(date_deb_fld, 1, 2, 1, 1)

        date_fin_fld = QgsDateTimeEdit(widget_liasse)
        date_fin_fld.setCalendarPopup(True)
        date_fin_fld.setDisplayFormat("dd/MM/yyyy")
        date_fin_fld.setMinimumSize(QtCore.QSize(130, 0))
        date_fin_fld.field = "date_fin"

        if default_value and "date_fin" in default_value.keys():
            date_fin_fld.setDateTime(QtCore.QDateTime.fromString(default_value["date_fin"], "dd/MM/yyyy"))
        else:
            date_fin_fld.clear()

        if data["duree"] >= 0:
            date_fin_fld.setEnabled(False)

        horizontalLayout.addWidget(date_fin_fld, 1, 3, 1, 1)

        statut_fld = QtWidgets.QComboBox(widget_liasse)
        statut_fld.addItem("")
        statut_fld.field = "statut"
        if liasse_statut:
            for data_ in liasse_statut:
                statut = data_['type']
                statut_fld.addItem(statut)
        
        # statut_fld.setCurrentText("")
        if default_value and "statut" in default_value.keys():
            if default_value["statut"] is not None:
                statut_fld.setCurrentText(default_value["statut"])
            else:
                statut_fld.setCurrentText("")
        
        horizontalLayout.addWidget(statut_fld, 1, 4, 1, 1)

        gridLayout.addWidget(widget_liasse, pos, 0, 1, 2)


        return widget_liasse
    
    def getFormLiasseValues(self, widget):
        if len(widget.children()) < 6:
            return None

        qwidget = widget.children()

        result = {
            "required": widget.required,
            "field_name": widget.field,
            "text": widget.label,
            "type": widget.type,
            "multiple": widget.multiple
        }

        values = {}
        for wdg in qwidget:
            val = None
            senderClass = wdg.metaObject().className()
            if senderClass == "QgsDateTimeEdit":
                if wdg.text() and wdg.text() != 'NULL':
                    val = wdg.text().strip()
            elif senderClass == "QgsFileWidget":
                if widget.type == self.type_generate_id and not wdg.filePath():
                    val = self.type_generate_txt
                elif wdg.filePath():
                    val = wdg.filePath()
            elif senderClass == "QComboBox":
                if wdg.currentText() and  wdg.currentText() != '':
                    val = wdg.currentText()
            else:
                continue

            values[wdg.field] = val

        result["values"] = values

        return result
    
    def getLiasseConfig(self):
        return self.liasse_config

    def setLiasseConfig(self, data):
        self.liasse_config = data

    def setLiasseStatut(self, data):
        self.liasse_statut = data

    def getLiasseStatut(self):
        return self.liasse_statut
    
    def getDefaultLiasseValue(self):
        return self.default_liasse_value
    
    def setDefaultLiasseValue(self, data):
        self.default_liasse_value = data

    def getBackendUrl(self):
        url_be = Config().getBackendUrl()
        url = url_be if url_be.endswith("/") else "%s/" % url_be
        return "%s%s" % (url, self.srv_upload)
    
    def execCmd(self, command):
        proc = subprocess.run(command, shell=True, capture_output=True)
        return proc.stdout.decode("utf-8")
    

    def onSave(self):
        plot = self.tables.getParcelleLot()

        if len(plot) == 0:
            QMessageBox.warning(self, "Erreur",
                                "Veuillez ajouter au moins une parcelle dans le lot !",
                                QMessageBox.Ok)
            return
        
        if not self.cmb_liasse.currentText():
            QMessageBox.warning(self, "Erreur",
                                "Veuillez choisir un liasse !",
                                QMessageBox.Ok)
            return
        
        # for row in range(self.tableWidgetPLot.rowCount()):
        #     item = self.tableWidgetPLot.item(row, 0)
        #     print("plot: ",item.text())
        # print("p dispo: ", self.tableWidgetPDispo.rowCount())
        

        for field_liasse in self.liasse_fields:
            dt = self.getFormLiasseValues(field_liasse)
            # print("dt: ",dt)
            if not dt['values']['file']:
                QMessageBox.warning(None, "Erreur",
                                    'Veuillez remplir le champ "%s".' % dt['text'], QMessageBox.Ok)
                return

        self.uploadFile()

    def uploadFile(self):
        url_upload = self.getBackendUrl()

        for field_liasse in self.liasse_fields:
            dt = self.getFormLiasseValues(field_liasse)

            if not dt["multiple"] or (not dt['required'] and not dt['values']['file']):
                continue
            
            id_parcelle = ""
            num_rows = self.tableWidgetPLot.rowCount()

            if num_rows > 0:
                id_list = []
                for row in range(num_rows):
                    item = self.tableWidgetPLot.item(row, 0)
                    if item is not None:
                        id_list.append(item.text())
                id_parcelle = ",".join(id_list)


            id_parcelle_dispo = ""
            num_rows_dispo = self.tableWidgetPDispo.rowCount()

            if num_rows_dispo > 0:
                id_list_dipo = []
                for row_dispo in range(num_rows_dispo):
                    item_dispo = self.tableWidgetPDispo.item(row_dispo, 0)
                    if item_dispo is not None:
                        id_list_dipo.append(item_dispo.text())
                id_parcelle_dispo = ",".join(id_list_dipo) 


            id_liasse = dt['field_name']

            fichier = dt['values']['file']

            date_debut = '' if not dt['values']['date_debut'] else dt['values']['date_debut']
            date_fin = '' if not dt['values']['date_fin'] else dt['values']['date_fin']

            multi_parcelles = 'true'
            statut = '' if not dt['values']['statut'] else dt['values']['statut']

            data = self.db.getLiasseById(id_liasse)
            liasse_code = data[0]['code']

            params = {
                'id_parcelle': id_parcelle,
                'id_liasse': id_liasse,
                "date_debut": date_debut,
                "date_fin": date_fin,
                'multi_parcelles': multi_parcelles,
                'user_name': self.getUserName(),
                'statut': statut,
                'id_parcelle_dispo': id_parcelle_dispo
            }

            if dt['type'] == self.type_generate_id:
                # project_path = Config().getPluginDir()
                # if liasse_code == 'LPUB':
                #     path_file = os.path.join(project_path,'command/generate_LPUB.txt')
                # elif liasse_code == 'RGS':
                #     path_file = os.path.join(project_path,'command/generate_RGS.txt')

                # try:
                #     with open(path_file, 'r') as file:
                #         content = file.read()
                #         res = self.execCmd(content)
                #         if not dt['values']['file']:
                #             QMessageBox.warning(None, "Erreur",
                #                                 'Veuillez verifier la commande.', QMessageBox.Ok)
                #             return
                #         file_upload = open(res, 'rb')
                #         file = {'fichier': file_upload}
                        
                # except Exception as e:
                #     print(e)



                file_upload = open(os.path.join(os.path.dirname(__file__), '../../', self.file_generate), 'rb')
                file = [('fichier', (self.file_generate, file_upload))]
                
                # file = [('fichier', (self.file_generate, open(os.path.join(os.path.dirname(__file__), '../../', self.file_generate), 'rb')))]
                
            else:
                file_upload = open(fichier, 'rb')
                file = {'fichier': file_upload}
                # file = {'fichier': open(fichier, 'rb')}

            response = requests.post(url_upload, files=file, data=params)
            file_upload.close()

            if response.status_code != 200:
                QMessageBox.warning(None, "Erreur", f'Erreur lors de l\'enregistrement! Erreur {response.status_code}', QMessageBox.Ok)
                return False
                
        self.close()
        return True
    
    def getUserName(self):
        user_name = Config().getUserName()
        if not user_name:
            user_name = "user mode dev"
        return user_name
    
    def getComboLiasse(self):
        return self.cmb_liasse
    
    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())
    
    
    def onChangeComboLiasse(self):
        liasse_statut = self.getLiasseStatut()
        id_liasse = self.getValueCombo(self.getComboLiasse())
        # print("liasse: ",id_liasse)
        # print("autre: ",self.cmb_liasse.currentText())
    
        if id_liasse:
            self.liasse_gpbox.show()
            data = self.db.getLiasseById(id_liasse)
            # print("data onchange: ",data)
            if data:
                for dt in data:
                    field = {
                        "alias": dt["description"],
                        "field": dt["id"],
                        "type": dt["type"],
                        "required": dt["require"],
                        "multi_parcelles":  dt["multi_parcelles"],
                        "duree":  dt["duree"]
                    }
                    fld = self.createLiasseWidget(field, 0, liasse_statut, self.parcelle_liasse)

                    self.liasse_fields.append(fld)

                    self.create_liasse = True
        else:
            self.liasse_gpbox.hide()

        # self.show()