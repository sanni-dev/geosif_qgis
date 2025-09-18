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
import tempfile

from qgis.PyQt import uic, QtWidgets, QtCore
from qgis.PyQt.QtWidgets import QMessageBox
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.gui import QgsDateTimeEdit, QgsFileWidget, QgsFieldComboBox

from project.utils.util import Util
from config import Config
from project.edition.fiche.multi_liasse.show_multi_liasse import ShowMultiLiasse
from project.edition.fiche.multi_liasse.multi_liasse_db import MultiLiasseDb
from .fiche_parcelle_dialog import FicheParcelleDialog
        
pluginPath = os.path.split(os.path.dirname(__file__))[0]

# This loads your .ui file so that PyQt can populate your plugin with the elements from Qt Designer
WIDGET, BASE = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'edition', 'fiche', 'fiche_dialog.ui'))


class FicheDialog(QtWidgets.QDialog, WIDGET):
    lbl_minsize = 150
    data_form = None
    data_sheet = None
    liasse_config = []
    liasse_data = []
    srv_download = "liasse/download"
    type_generate_id = 2
    type_generate_txt = "generate"
    liasse_statut = []

    def __init__(self, callback=None):
        """Constructor."""
        super(FicheDialog, self).__init__(None)
        self.setupUi(self)

        self.callback = callback
        
        self.setSignal()
        
        self.util = Util()

        self.db = MultiLiasseDb()
        
    def setSignal(self):
        self.btn_cancel.clicked.connect(self.close)
        self.btn_save.clicked.connect(self.onSave)
        self.btn_up_id_parcelle.clicked.connect(self.onUpdateIdParcelle)

    def showDialog(self):
        fields_config = self.getFieldsParams()
        
        self.win_fields = []
        for ifld, field in enumerate(fields_config): 
            if not field['edit']:
                continue
            
            fld = None
            default_value = self.getFieldValue(field["field"])
            if field["type"] == "date":
                fld = self.createDateWidget(field, ifld, default_value)
            elif field["type"] in ["text", "integer", "real"]:
                fld = self.createTextWidget(field, ifld, default_value)
            elif field["type"] in ["bool", "list"]:
                fld = self.createComboBoxWidget(field, ifld, default_value)
            elif field["type"] == "photo":
                fld = self.createFileWidget(field, ifld, default_value)
                
            if fld:
                self.win_fields.append(fld)

        data_sheet = self.getDefaultValues()
        liasse_config = self.getLiasseConfig()
        liasse_statut = self.getLiasseStatut()
        self.liasse_fields = []
        if data_sheet and data_sheet["sys_table"] == "parcelle" and liasse_config and len(liasse_config) > 0:
            for ifld, cfg in enumerate(liasse_config):
                default_values = self.getLiasseById(cfg["id"])
                # print("default val: ",default_values)
                field = {
                    "alias": cfg["description"],
                    "field": cfg["id"],
                    "type": cfg["type"],
                    "required": cfg["require"],
                    "multi_parcelles":  cfg["multi_parcelles"],
                    "duree":  cfg["duree"]
                }

                fld = self.createLiasseWidget(field, ifld, default_values, liasse_statut)

                self.liasse_fields.append(fld)
        else:
            self.liasse_gpbox.hide()
        
        self.show()
        
    def createDateWidget(self, data, pos, default_value=None):
        widget_date = QtWidgets.QWidget(self.sheet_widget)       
        widget_date.required = data["required"]      
        widget_date.field = data["field"]     
        widget_date.label = data["alias"]
        widget_date.type = data["type"]
        horizontalLayout = QtWidgets.QHBoxLayout(widget_date)
        
        label = '%s : <span style="color:#ff0000;" >*</span>' % data["alias"] if data["required"] else '%s :' % data["alias"]
        date_lbl = QtWidgets.QLabel(widget_date)
        date_lbl.setMinimumSize(QtCore.QSize(self.lbl_minsize, 0))
        date_lbl.setMaximumSize(QtCore.QSize(self.lbl_minsize, 16777215))
        date_lbl.setText(label)
        horizontalLayout.addWidget(date_lbl)
        
        date_fld = QgsDateTimeEdit(widget_date)
        date_fld.setCalendarPopup(True)
        date_fld.setDisplayFormat("dd/MM/yyyy")
                
        if default_value:            
            date_fld.setDateTime(QtCore.QDateTime.fromString(default_value, "dd/MM/yyyy"))
        else:
            date_fld.clear()
            
        date_fld.setObjectName(data["field"])
        horizontalLayout.addWidget(date_fld)
        self.sheetGridLayout.addWidget(widget_date, pos, 0, 1, 2)
                
        return widget_date
        
    def createTextWidget(self, data, pos, default_value=None):
        widget_text = QtWidgets.QWidget(self.sheet_widget)      
        widget_text.required = data["required"]     
        widget_text.field = data["field"]   
        widget_text.label = data["alias"]
        widget_text.type = data["type"]
        horizontalLayout = QtWidgets.QHBoxLayout(widget_text)

        label = '%s : <span style="color:#ff0000;" >*</span>' % data["alias"] if data["required"] else '%s :' % data["alias"]
        text_lbl = QtWidgets.QLabel(widget_text)
        text_lbl.setMinimumSize(QtCore.QSize(self.lbl_minsize, 0))
        text_lbl.setMaximumSize(QtCore.QSize(self.lbl_minsize, 16777215))
        text_lbl.setText(label)
        horizontalLayout.addWidget(text_lbl)
        
        text_fld = QtWidgets.QLineEdit(widget_text)
        text_fld.setObjectName(data["field"])
        text_fld.setText(default_value)
        horizontalLayout.addWidget(text_fld)
        self.sheetGridLayout.addWidget(widget_text, pos, 0, 1, 2)
        
        if data["type"] == "integer":
            self.util.filterInt(text_fld)        
        elif data["type"] == "real":
            self.util.filterFloat(text_fld)
        
        return widget_text
        
    def createComboBoxWidget(self, data, pos, default_value=None):
        widget_combo = QtWidgets.QWidget(self.sheet_widget)
        widget_combo.required = data["required"]
        widget_combo.field = data["field"]  
        widget_combo.label = data["alias"]
        widget_combo.type = data["type"]
        horizontalLayout = QtWidgets.QHBoxLayout(widget_combo)

        label = '%s : <span style="color:#ff0000;" >*</span>' % data["alias"] if data["required"] else '%s :' % data["alias"]
        combo_lbl = QtWidgets.QLabel(widget_combo)
        combo_lbl.setMinimumSize(QtCore.QSize(self.lbl_minsize, 0))
        combo_lbl.setMaximumSize(QtCore.QSize(self.lbl_minsize, 16777215))
        combo_lbl.setText(label)
        horizontalLayout.addWidget(combo_lbl)
        
        combo_fld = QtWidgets.QComboBox(widget_combo)
        combo_fld.setObjectName(data["field"])
        combo_fld.addItem("")
        
        curIndex = 0
        if data["type"] == "bool":
            data_choice = [{"libelle": "Oui", "value": "true"}, {"libelle": "Non", "value": "false"}]
        else:
            data_choice = data['list_value']
        for i, dt in enumerate(data_choice):
            combo_fld.addItem(str(dt['libelle']), str(dt['value']))
            
            if str(default_value).lower() == str(dt['value']).lower():
                curIndex = i + 1
                
        combo_fld.setCurrentIndex(curIndex)
                
        horizontalLayout.addWidget(combo_fld)
        self.sheetGridLayout.addWidget(widget_combo, pos, 0, 1, 2)
        
        return widget_combo
        
    def createFileWidget(self, data, pos, default_value=None, parent=None):
        if not parent:
            parent_widget = self.sheet_widget
            gridLayout = self.sheetGridLayout
        else:
            parent_widget = parent
            gridLayout = self.liasseGridLayout

        widget_file = QtWidgets.QWidget(parent_widget)
        widget_file.required = data["required"]     
        widget_file.field = data["field"]  
        widget_file.label = data["alias"]
        widget_file.type = data["type"]
        horizontalLayout = QtWidgets.QHBoxLayout(widget_file)

        label = '%s : <span style="color:#ff0000;" >*</span>' % data["alias"] if data["required"] else '%s :' % data["alias"]
        file_lbl = QtWidgets.QLabel(widget_file)
        file_lbl.setMinimumSize(QtCore.QSize(self.lbl_minsize, 0))
        file_lbl.setMaximumSize(QtCore.QSize(self.lbl_minsize, 16777215))
        file_lbl.setText(label)
        horizontalLayout.addWidget(file_lbl)
        
        widget_file_fld = QgsFileWidget(widget_file)
        widget_file_fld.setObjectName(data["field"])
        widget_file_fld.setFilePath(default_value)
        
        if data["type"] == "photo":
            widget_file_fld.setDialogTitle( "Choisissez un fichier images" )
            widget_file_fld.setFilter( "Fichier images (*.jpg;*.jpeg;*.png;*.gif)" )
        
        horizontalLayout.addWidget(widget_file_fld)

        if parent and default_value:
            btn_view = QtWidgets.QPushButton(widget_file)
            btn_view.setMinimumSize(QtCore.QSize(23, 23))
            btn_view.setMaximumSize(QtCore.QSize(23, 23))
            btn_view.setText("")
            self.util.setIconButton(btn_view, "viewcf.png", isFlat=True)
            btn_view.clicked.connect(lambda : self.showFile(data["field"], default_value))
            horizontalLayout.addWidget(btn_view)

        gridLayout.addWidget(widget_file, pos, 0, 1, 2)

        return widget_file


    def createLiasseWidget(self, data, pos, default_value=None, liasse_statut=None):
        parent_widget = self.liasse_gpbox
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

        date_deb_lbl = QtWidgets.QLabel(widget_liasse)
        date_deb_lbl.setText("Date de début :")
        horizontalLayout.addWidget(date_deb_lbl, 0, 3, 1, 1)

        date_fin_lbl = QtWidgets.QLabel(widget_liasse)
        date_fin_lbl.setText("Date de fin :")
        horizontalLayout.addWidget(date_fin_lbl, 0, 4, 1, 1)

        statut_lbl = QtWidgets.QLabel(widget_liasse)
        statut_lbl.setText("Statut :")
        horizontalLayout.addWidget(statut_lbl, 0, 5, 1, 1)

        widget_file_fld = QgsFileWidget(widget_liasse)
        widget_file_fld.setObjectName(data["field"])
        widget_file_fld.field = "file"

        if default_value and "file_basename" in default_value.keys():
            widget_file_fld.setFilePath(default_value["file_basename"])

        if data["multi_parcelles"] or int(data["type"]) == self.type_generate_id:
            widget_file_fld.setEnabled(False)

        horizontalLayout.addWidget(widget_file_fld, 1, 0, 1, 1)

        btn_view = QtWidgets.QPushButton(widget_liasse)
        btn_view.setMinimumSize(QtCore.QSize(23, 23))
        btn_view.setMaximumSize(QtCore.QSize(23, 23))
        btn_view.setText("")
        self.util.setIconButton(btn_view, "viewcf.png", isFlat=True)

        if default_value and "file_basename" in default_value.keys():
            btn_view.clicked.connect(lambda: self.showFile(data["field"], default_value["file_basename"]))

        horizontalLayout.addWidget(btn_view, 1, 1, 1, 1)

        if data["multi_parcelles"]:
            btn_liasse_multi = QtWidgets.QPushButton(widget_liasse)
            btn_liasse_multi.setMinimumSize(QtCore.QSize(23, 23))
            btn_liasse_multi.setMaximumSize(QtCore.QSize(23, 23))
            btn_liasse_multi.setText("L")

            if default_value and "file_basename" in default_value.keys():
                btn_liasse_multi.clicked.connect(lambda: self.showLiasseMulti(data, default_value))
        else:
            btn_liasse_multi = QtWidgets.QLabel(widget_liasse)
            btn_liasse_multi.setText('')
            btn_liasse_multi.setMinimumSize(QtCore.QSize(23, 23))
            btn_liasse_multi.setMaximumSize(QtCore.QSize(23, 23))

        horizontalLayout.addWidget(btn_liasse_multi, 1, 2, 1, 1)

        date_deb_fld = QgsDateTimeEdit(widget_liasse)
        date_deb_fld.setCalendarPopup(True)
        date_deb_fld.setDisplayFormat("dd/MM/yyyy")
        date_deb_fld.setMinimumSize(QtCore.QSize(105, 0))
        date_deb_fld.setMaximumSize(QtCore.QSize(105, 16777215))
        date_deb_fld.field = "date_debut"

        if default_value and "date_debut" in default_value.keys():
            date_deb_fld.setDateTime(QtCore.QDateTime.fromString(default_value["date_debut"], "dd/MM/yyyy"))
        else:
            date_deb_fld.clear()

        if data["multi_parcelles"] or data["duree"] == 0:
            date_deb_fld.setEnabled(False)

        horizontalLayout.addWidget(date_deb_fld, 1, 3, 1, 1)

        date_fin_fld = QgsDateTimeEdit(widget_liasse)
        date_fin_fld.setCalendarPopup(True)
        date_fin_fld.setDisplayFormat("dd/MM/yyyy")
        date_fin_fld.setMinimumSize(QtCore.QSize(105, 0))
        date_fin_fld.setMaximumSize(QtCore.QSize(105, 16777215))
        date_fin_fld.field = "date_fin"

        if default_value and "date_fin" in default_value.keys():
            date_fin_fld.setDateTime(QtCore.QDateTime.fromString(default_value["date_fin"], "dd/MM/yyyy"))
        else:
            date_fin_fld.clear()

        if data["multi_parcelles"]  or data["duree"] >= 0:
            date_fin_fld.setEnabled(False)

        horizontalLayout.addWidget(date_fin_fld, 1, 4, 1, 1)

        statut_fld = QtWidgets.QComboBox(widget_liasse)
        statut_fld.addItem("")
        statut_fld.field = "statut"
        if liasse_statut:
            for data_ in liasse_statut:
                statut = data_['type']
                statut_fld.addItem(statut)
        # statut_fld = QgsFieldComboBox(widget_liasse)
        # statut_fld.filters()
        # statut_fld.addItems(["","a","b"])
        # statut_fld.addItem("a")
        # statut_fld.addItem("b")
        # statut_fld.setCurrentText("b")
        # print(statut_fld.currentText())
        

        if default_value and "statut" in default_value.keys():
            if default_value["statut"] is not None:
                statut_fld.setCurrentText(default_value["statut"])
            else:
                statut_fld.setCurrentText("")

        if data["multi_parcelles"]:
            statut_fld.setEnabled(False)

        horizontalLayout.addWidget(statut_fld, 1, 5, 1, 1)

        gridLayout.addWidget(widget_liasse, pos, 0, 1, 2)

        return widget_liasse

    def getFieldValue(self, key):
        val = None
        data = self.getDefaultValues()
        if data:
            if key in data.keys():
                val = str(data[key]) if data[key] else ''
        
        return val

    def setDataform(self, data):
        self.data_form = data

    def getFieldsParams(self):
        data = []
        if self.data_form:
            data = sorted(self.data_form['json_config'], key=lambda d: d['field'])
        
        return data

    def setDataSheet(self, data):
        self.data_sheet = data
        
    def getDefaultValues(self):
        return self.data_sheet
        
    def getFormValues(self, widget): 
        # Structure [layout, label, widget (lineedit, date, combo...)]
        if len(widget.children()) < 3:
            return None
            
        qlabel = widget.children()[1]        
        qwidget = widget.children()[2:]
            
        result = {
            "required": widget.required,
            "field_name": widget.field,
            "text": widget.label,
            "type": widget.type
        }
        
        values = None
        for wdg in qwidget:
            senderClass = wdg.metaObject().className()
            if senderClass == "QLineEdit":
                if wdg.text():
                    values = wdg.text().strip()
            elif senderClass in ["QgsDateTimeEdit", "QDateEdit", "QDateTimeEdit"]:
                if wdg.text() and wdg.text() != 'NULL':
                    values = wdg.text().strip()
            elif senderClass == "QComboBox":
                values = wdg.itemData(wdg.currentIndex())
            elif senderClass == "QgsFileWidget": 
                if wdg.filePath():
                    values = wdg.filePath()
                
        result["value"] = values
        
        return result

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

    def setLiasseConfig(self, data):
        self.liasse_config = data

    def getLiasseConfig(self):
        return self.liasse_config

    def setLiasseData(self, data):
        self.liasse_data = data

    def getLiasseById(self, id_liasse):
        for liasse in self.liasse_data:
            if liasse['id_liasse'] == id_liasse:
                return liasse

        return None
    
    def setLiasseStatut(self, data):
        self.liasse_statut = data

    def getLiasseStatut(self):
        return self.liasse_statut

    def getBackendUrl(self):
        url_be = Config().getBackendUrl()
        url = url_be if url_be.endswith("/") else "%s/" % url_be
        return "%s%s" % (url, self.srv_download)

    def showFile(self, id_liasse, default_value):
        url_download = self.getBackendUrl()
        params = {
            "id_parcelle": self.data_sheet['id_obj'],
            "id_liasse": id_liasse
        }

        response = requests.get(url_download, params=params, allow_redirects=True)

        if response.status_code != 200:
            QMessageBox.warning(None, "Erreur",
                                'Fichier liasse non trouvé sur le serveur. Veuillez contacter un responsable.', QMessageBox.Ok)
            return

        filename = os.path.join(tempfile.mkdtemp(), default_value)
        open(filename, 'wb').write(response.content)

        QDesktopServices.openUrl(QUrl(QUrl("file:///%s" % filename)))

    def showLiasseMulti(self, liasse, parcelle_liasse):
        res = self.db.getLiasseMultiParcelle()
        if res == False :
            QMessageBox.information(None, "Information", "Aucune donnée liasse multiparcelles!", QMessageBox.Ok)
        else :
            self.win_fiche = ShowMultiLiasse(liasse, parcelle_liasse)
            self.win_fiche.setWindowTitle("Liasses mutiples")
            
            liasse_config = self.db.getLiasseConfig()
            statut_liasse = self.db.getLiasseStatut()

            self.win_fiche.setLiasseConfig(liasse_config)
            self.win_fiche.setLiasseStatut(statut_liasse)
            self.win_fiche.setDefaultLiasseValue(liasse['alias'])
            self.win_fiche.showDialog()
        # QMessageBox.warning(None, "Erreur", 
        #                                   'Le liasse "%s" et document "%s".' %(liasse,document), QMessageBox.Ok)
        # return


    def onSave(self):
        data_form = []
        for field in self.win_fields:
            dt = self.getFormValues(field)
            
            if dt['required'] and not dt['value']:
                QMessageBox.warning(None, "Erreur", 
                                          'Le champ "%s" est obligatoires.' % dt['text'], QMessageBox.Ok)
                return
                
            data_form.append(dt)
            
        data = {
            "table": self.data_sheet['sys_table'],
            "id_obj": self.data_sheet['id_obj'],
            "data": data_form
        }

        if data["table"] == "parcelle" and self.liasse_gpbox.isVisible():
            data["data_liasse"] = []
            for field_liasse in self.liasse_fields:
                dt = self.getFormLiasseValues(field_liasse)

                if dt["multiple"] or (not dt['required'] and not dt['values']['file']):
                    continue

                if dt['required'] and not dt['values']['file']:
                    continue
                    # QMessageBox.warning(None, "Erreur",
                    #                     'Le champ liasse "%s" est obligatoires.' % dt['text'], QMessageBox.Ok)
                    # return

                data_liasse = {
                    "id_liasse": dt['field_name'],
                    "path_file": dt['values']['file'],
                    "date_debut": '' if not dt['values']['date_debut'] else dt['values']['date_debut'],
                    "date_fin": '' if not dt['values']['date_fin'] else dt['values']['date_fin'],
                    "type_liasse": dt['type'],
                    "multi_parcelles": 'true' if dt['multiple'] else 'false',
                    "statut": dt['values']['statut']
                }

                data["data_liasse"].append(data_liasse)

        # print("DAATA: ",data)
        self.callback(data)
    
    def manageUi(self, table):
        bFicheParcelle = (table == 'parcelle')
        self.parcelle_widget.setVisible(bFicheParcelle)

    def setIdParcelle(self, id_object):
        self.id_parcelle.setText(id_object)
    
    def getIdParcelle(self):
        return self.id_parcelle.text()
    
    def onUpdateIdParcelle(self):
        bOk = self.util.showConfirmationMessageBox('Vous allez modifier la clé primaire de la parcelle. Voulez-vous continuer ?')
        if not bOk:
            return

        self.oFicheParcelleDialog = FicheParcelleDialog(self.getIdParcelle(), self.setIdParcelle)
        self.oFicheParcelleDialog.show()