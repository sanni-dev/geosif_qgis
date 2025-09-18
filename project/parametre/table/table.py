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
from functools import partial

from qgis.PyQt import QtWidgets
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QTreeWidgetItem, QWidget, QHBoxLayout, QPushButton, QMessageBox

from .table_bdd import TableDb
from .field_dialog import FieldDialog


class TableParametre:

    def __init__(self, parent=None):
        self.parent = parent

        self.db = TableDb()
        
    def setSignal(self):
        self.parent.btn_add_table.clicked.connect(self.addTable)
        
    def initParams(self, parent_expand=None, child_expand=None):
        self.initCombo()
        self.initTree(parent_expand, child_expand)

    def getTableCombo(self):
        return self.parent.cmb_tables

    def getTableTree(self):
        return self.parent.treeTableWidget

    def initCombo(self):
        cmb = self.getTableCombo()
        cmb.clear()
        cmb.addItem('', '')

        data = self.db.getDataTableSys()
        for dt in data:
            cmb.addItem(dt['label'], dt['value'])

        cmb.setCurrentIndex(0)

    def initTree(self, parent_expand, child_expand):
        self.setHeaderTree()
        tree = self.getTableTree()
        tree.clear()
        data = self.db.getDataTree()
        for parent_val in data:
            item = QTreeWidgetItem([parent_val['sys_tablename']])

            tree.addTopLevelItem(item)
            tree.setItemWidget(item, 2, self.createTreeBtn("icons/add.png", parent_val, "Ajouter un champ", self.addField))
            tree.setItemWidget(item, 4, self.createTreeBtn("icons/mActionDeleteSelectedFeatures.png", parent_val, "Retirer la table", self.deleteTable))

            if parent_expand == parent_val['sys_tablename']:
                tree.expandItem(item)

            if parent_val['json_config']:
                json_config = sorted(parent_val['json_config'], key=lambda d: d['field'])
                for i, child_val in enumerate(json_config):
                    if parent_val['sys_tablename'] == "parcelle" and child_val['field'] == "id_parcelle":
                        continue

                    if "default_value" not in child_val.keys():
                        child_val['default_value'] = ""

                    child_field = QTreeWidgetItem([child_val['field']])
                    item.addChild(child_field)

                    if parent_expand == parent_val['sys_tablename'] and child_expand == child_val['field']:
                        tree.expandItem(child_field)

                    data_child = {
                        "id_table": parent_val['id_table'],
                        "sys_tablename": parent_val['sys_tablename'],
                        "json_config_dim": parent_val['json_config_dim'],
                        "child": child_val
                    }
                    tree.setItemWidget(child_field, 3, self.createTreeBtn("icons/edit_attrs.png", data_child, "Modifier le champ", self.updateField));
                    tree.setItemWidget(child_field, 4, self.createTreeBtn("icons/mActionDeleteSelectedFeatures.png", data_child, "Supprimer le champ", self.deleteField, is_delfield=True))

                    child_alias = QTreeWidgetItem(["Alias", child_val['alias']])
                    child_field.addChild(child_alias)

                    child_type = QTreeWidgetItem(["Type", self.getLabelTypeField(child_val['type'])])
                    child_field.addChild(child_type)

                    child_default = QTreeWidgetItem(["Valeur par défaut", child_val['default_value']])
                    child_field.addChild(child_default)

                    child_edit = QTreeWidgetItem(["Editable", self.getBoolField(child_val['edit'])])
                    child_field.addChild(child_edit)

                    child_edit = QTreeWidgetItem(["Obligatoire", self.getBoolField(child_val['required'])])
                    child_field.addChild(child_edit)

        # tree.expandAll()

    def setHeaderTree(self):
        tree = self.getTableTree()

        header = tree.header()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)

        tree.setColumnWidth(2, 10)
        tree.setColumnWidth(3, 10)
        tree.setColumnWidth(4, 10)

        tree.setHeaderLabels(["", "", "", "", "", ""])

    def createTreeBtn(self, pathImage, data, tooltip=None, callback=None, is_delfield=False):
        src = os.path.join(self.parent.parent.plugin_dir, pathImage)
        icone = QIcon(src)

        oWidget = QWidget()
        oLayout = QHBoxLayout(oWidget)

        okButton = QPushButton()
        okButton.setFlat(True)
        okButton.setIcon(icone)

        if is_delfield and data["child"]["field"] == "id_parcelle":
            okButton.setEnabled(False)

        if callback:
            okButton.clicked.connect(partial(callback, data))

        if tooltip:
            okButton.setToolTip(tooltip)

        oLayout.addWidget(okButton)
        oLayout.setAlignment(Qt.AlignCenter)
        oLayout.setContentsMargins(0, 0, 0, 0)
        oWidget.setLayout(oLayout)
        return oWidget

    def getLabelTypeField(self, type_field):
        for type in self.db.type_field:
            if type["value"] == type_field:
                return type["label"]

        return ""

    def getBoolField(self, bool):
        return "Oui" if bool else "Non"

    def addTable(self):
        cmb = self.getTableCombo()

        table = cmb.itemData(cmb.currentIndex())
        if not table:
            QMessageBox.warning(None, "Erreur", "Veuillez choisir une table dans la liste.", QMessageBox.Ok)

            return

        if self.db.addTable(table):
            self.initParams(table)

    def deleteTable(self, data):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment retirer cette table ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            if self.db.deleteTable(data):
                self.initParams()

    def addField(self, data):
        win = FieldDialog(self, data)
        win.setMode("add")
        win.setWindowTitle("Ajout d'un champ")
        win.showDialog()

    def updateField(self, data):
        win = FieldDialog(self, data)
        win.setMode("update")
        win.setWindowTitle("Modification d'un champ")
        win.showDialog()

    def deleteField(self, data):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ce champ de la table ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QtWidgets.QMessageBox.Yes:
            if self.db.deleteField(data):
                self.initParams(data['sys_tablename'])


        
        
