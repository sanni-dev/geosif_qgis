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

from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox

from .table_bdd import TableDb
from project.utils.util import Util
from .list_dialog import ListDialog

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'parametre', 'table', 'field_dialog.ui'))

class FieldDialog(QDialog, FORM_CLASS):
    list_values = []

    def __init__(self, parent, data):
        """Constructor."""
        super(FieldDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.setFixedSize(325, 270)

        self.parent = parent
        self.data = data

        self.db = TableDb()
        self.util = Util()

        self.addValidator()
        self.setSignal()

        self.util.setIconButton(self.btn_add_list, 'detail.png')
        self.btn_add_list.hide()

    def addValidator(self):
        self.util.filterField(self.field_name)
        
    def setSignal(self):        
        self.field_cancel.clicked.connect(self.close)
        self.field_save.clicked.connect(self.saveField)
        self.field_type.currentIndexChanged.connect(self.typeFieldsChanged)
        self.btn_add_list.clicked.connect(self.openListDlg)

    def typeFieldsChanged(self):
        type = self.getType()

        if type == "list":
            self.btn_add_list.show()
        else:
            self.btn_add_list.hide()

    def openListDlg(self):
        data = []
        if self.getMode() == "update":
            data = self.db.getDataList(self.getData())
        self.setListValues(data)
        ListDialog(self).show(data)

    def getData(self):
        return self.data

    def setMode(self, mode):
        self.mode = mode

    def getMode(self):
        return self.mode

    def loadType(self, default=None):
        self.field_type.clear()
        self.field_type.addItem('', '')

        curr_index = 0
        for idx, dt in enumerate(self.db.type_field):
            self.field_type.addItem(dt['label'], dt['value'])

            if default == dt['value']:
                curr_index = idx+1

        self.field_type.setCurrentIndex(curr_index)

    def getType(self):
        return self.field_type.itemData(self.field_type.currentIndex())

    def showDialog(self):
        default_type = None
        data = self.getData()

        if self.getMode() == "update":
            self.field_name.setText(data['child']['field'])
            self.field_alias.setText(data['child']['alias'])

            if "default_value" not in data['child'].keys():
                default_value = ""
            else:
                default_value = data['child']['default_value']
            self.field_default_value.setText(default_value)
            default_type = data['child']['type']
            self.setEdit(data['child']['edit'])
            self.setRequired(data['child']['required'])

            if data['child']['field'] == "id_parcelle":
                self.field_name.setEnabled(False)
                self.field_alias.setEnabled(False)
                self.field_type.setEnabled(False)
                self.field_default_value.setEnabled(False)

        self.loadType(default_type)

        self.exec_()

    def setEdit(self, edit):
        if edit:
            self.field_edit_oui.setChecked(True)
            self.field_edit_non.setChecked(False)
        else:
            self.field_edit_oui.setChecked(False)
            self.field_edit_non.setChecked(True)

    def setRequired(self, required):
        if required:
            self.field_required_oui.setChecked(True)
            self.field_required_non.setChecked(False)
        else:
            self.field_required_oui.setChecked(False)
            self.field_required_non.setChecked(True)

    def getEdit(self):
        edit = 'false'
        if self.field_edit_oui.isChecked():
            edit = 'true'

        return edit

    def getRequired(self):
        required = 'false'
        if self.field_required_oui.isChecked():
            required = 'true'

        return required

    def setListValues(self, data):
        self.list_values = data

    def getListValues(self):
        return self.list_values

    def saveField(self):
        data_form = {
            "mode": self.getMode(),
            "name": self.field_name.text().strip(),
            "alias": self.field_alias.text().strip(),
            "default_value": self.field_default_value.text().strip(),
            "type": self.getType(),
            "edit": self.getEdit(),
            "required": self.getRequired(),
            "list_values": self.getListValues()
        }

        if not data_form["name"] or not data_form["alias"] or not data_form["type"]:
            QMessageBox.warning(None, "Erreur", "Tous les champs sont obligatoires.", QMessageBox.Ok)
            return

        if data_form["type"] == "list" and len(data_form["list_values"]) == 0:
            QMessageBox.warning(None, "Erreur", "Veuillez renseigner la liste de valeurs.", QMessageBox.Ok)
            return

        data_tree = self.getData()
        if self.db.saveField(data_tree, data_form):
            self.parent.initParams(data_tree['sys_tablename'], data_form['name'])
            self.close()
        
