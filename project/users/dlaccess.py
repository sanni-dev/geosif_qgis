# -*- coding: utf-8 -*-
"""
/***************************************************************************
 connexionDialog
                                 A QGIS plugin
 sig94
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
import json

from project.utils.db import Db

from PyQt5 import uic
from PyQt5.QtWidgets import QDialog, QMessageBox, QVBoxLayout, QCheckBox, QTreeWidget, QTreeWidgetItem, QHeaderView


FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', 'ui', 'users', 'dlaccess.ui'))


class DialogAtUserAccess(QDialog, FORM_CLASS):
    def __init__(self, geosif, id_group, label):
        """Constructor."""
        super(DialogAtUserAccess, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.setWindowTitle("Fonctionnalité(s) autorisée(s) pour : " + label)

        self.geosif = geosif
        self.id_group = id_group
        self.label = label
        self.db = Db()

        self.setSignal()
        self.showAccessWidget()

    def setSignal(self):
        self.btn_save_access.clicked.connect(self.saveConfigAccess)
        self.btn_cancel_access.clicked.connect(self.close)

    def showAccessWidget(self):
        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabels(["Fonctionnalités", "Accès"])

        header = tree_widget.header()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.resizeSection(0, 250)
        header.resizeSection(1, 50)

        access_value = self.getValueAccessJson()
        configJson = self.loadConfigJson()
        
        jsonMergeResult = self.mergeValueAccessToConfigjson(configJson, access_value)

        for category, items in jsonMergeResult.items():
            access_tree_widget = QTreeWidgetItem(tree_widget, [category])
            access_tree_widget.setExpanded(True)

            for item, details in sorted(items.items(), key=lambda x: x[1]['label']):
                child_item = QTreeWidgetItem(access_tree_widget, [details['label']])

                checkbox = QCheckBox()
                checkbox.setChecked(details['access'])

                tree_widget.setItemWidget(child_item, 1, checkbox)

                checkbox.clicked.connect(lambda checked, item=child_item: self.getCheckboxState(item))

        self.widget_access.setLayout(QVBoxLayout())
        self.widget_access.layout().addWidget(tree_widget)

    def saveConfigAccess(self):
        value_access = self.getCheckBoxValuesFromWidget()

        updated_database_result = self.updateDatabase(value_access)
        
        if updated_database_result == False:
            self.showMessageBox("Erreur lors de l'enregistrement de l'accès.")
            return False

        self.showMessageBox("Accès modifié! Veuillez vous reconnecter pour voir les modifications")
        self.close()

    def getCheckboxState(self, item):
        tree_widget = self.widget_access.findChild(QTreeWidget)
        if tree_widget:
            checkbox = tree_widget.itemWidget(item, 1)
            if isinstance(checkbox, QCheckBox):                
                return checkbox.isChecked()
        return False

    def mergeValueAccessToConfigjson(self, configJson, valueAccessJson):
        if configJson == False:
            print(f"Erreur: Le fichier '{configJson}' n'existe pas.")
            return False
        
        if valueAccessJson == False:
            return configJson

        jsonMergeResult = {
            category: {
                item: {
                    "label": access.get("label"),
                    "access": valueAccessJson.get(category, {}).get(item, True)
                }
                for item, access in items.items()
            }
            for category, items in configJson.items()
        }

        return jsonMergeResult
    
    def loadConfigJson(self):
        path_config_file = os.path.join(os.path.dirname(__file__), 'dataAccess', 'config.json')

        if not os.path.isfile(path_config_file):
            print(f"Erreur: Le fichier '{path_config_file}' n'existe pas.")
            return False
        
        with open(path_config_file) as f:
            config_data = json.load(f)

        return config_data

    def updateDatabase(self, value_access_json):
        sql = """
            UPDATE groupe
            SET access = '%s'
            WHERE id = %s
        """% (value_access_json, self.id_group)

        res = self.db.query(sql)

        if not res:
            return False
    
    def getValueAccessJson(self):
        sql = """
            SELECT access FROM groupe
            WHERE id = %s
        """% (self.id_group)

        res = self.db.selectAsArray(sql)

        if not res or res[0]['access'] == None:
            return False

        return res[0]['access']
    
    def getCheckBoxValuesFromWidget(self):
        tree_widget = self.widget_access.findChild(QTreeWidget)

        value_access = {}
        for i in range(tree_widget.topLevelItemCount()):
            category_item = tree_widget.topLevelItem(i)
            category = category_item.text(0)
            value_access[category] = {}

            for j in range(category_item.childCount()):
                child_item = category_item.child(j)
                item_label = child_item.text(0)

                checkbox = tree_widget.itemWidget(child_item, 1)
                if isinstance(checkbox, QCheckBox):
                    config_json = self.loadConfigJson()
                    for config_category, config_items in config_json.items():
                        for config_item, config_details in config_items.items():
                            if config_details["label"] == item_label:
                                value_access[category][config_item] = checkbox.isChecked()
                                break

        value_access_json = json.dumps(value_access, ensure_ascii=False)

        return value_access_json

    def showMessageBox(self, message):
        msgBox = QMessageBox()
        msgBox.setText(message)
        msgBox.exec_()