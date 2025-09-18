# -*- coding: utf-8 -*-
"""
/***************************************************************************
 parametreDialog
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
from project.utils.db import Db
from os.path import (
    expanduser
)
from PyQt5.QtWidgets import (
    QWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
    QMessageBox
)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt

class LiasseParametre:

    def __init__(self, parent=None):  
        self.parent = parent
        self.db = Db()

        self.border_styles = {
            'liasse_code': self.parent.liasse_code.styleSheet(),
            'liasse_description': self.parent.liasse_description.styleSheet(),
        }
        
    def setSignal(self):
        self.loadData()
        self.getComboType()
        self.parent.id_storing.clear()
        self.parent.liasse_required_yes.setChecked(True)
        self.parent.btn_save_liasse.clicked.connect(self.save)
        self.parent.btn_cancel_liasse.clicked.connect(self.initForm)

    def getComboType(self):
        sql = """
            SELECT id, libelle FROM type_liasse
            ORDER BY libelle ASC
        """

        res = self.db.selectAsArray(sql)
        if len(res) == 0:
            return False
        
        for data in res:
            liasse_type = data['libelle']
            self.parent.liasse_type.addItem(str(liasse_type))

    def loadData(self):
        sql = """
            SELECT * FROM liasse
            ORDER BY description ASC
        """

        res = self.db.selectAsArray(sql)        
        
        self.parent.liasse_table.setColumnWidth(0, 75)
        self.parent.liasse_table.setColumnWidth(1, 85)
        self.parent.liasse_table.setColumnWidth(2, 200)
        self.parent.liasse_table.setColumnWidth(3, 75)
        self.parent.liasse_table.setColumnWidth(4, 85)
        self.parent.liasse_table.setColumnWidth(5, 75)

        for row_number, row_data in enumerate(res):
            self.parent.liasse_table.insertRow(row_number)
            self.parent.liasse_table.setItem(row_number, 0, QTableWidgetItem(str(row_data['code'])))

            if not row_data['type']:
                libelle_type = ''
            else:
                sql_getLibelleType = """
                    SELECT libelle FROM type_liasse
                    WHERE id = {}
                """.format(row_data['type'])

                res_libelleType = self.db.selectAsArray(sql_getLibelleType)
                
                libelle_type = res_libelleType[0]['libelle']

            self.parent.liasse_table.setItem(row_number, 1, QTableWidgetItem(str(libelle_type)))
            self.parent.liasse_table.setItem(row_number, 2, QTableWidgetItem(str(row_data['description'])))

            if not row_data['duree']:
                duree = 0
            else:
                duree = row_data['duree']
            self.parent.liasse_table.setItem(row_number, 3, QTableWidgetItem(str(duree)))
            
            if row_data['require'] == True:
                self.parent.liasse_table.setItem(row_number, 4, QTableWidgetItem("Oui"))
            else:
                self.parent.liasse_table.setItem(row_number, 4, QTableWidgetItem("Non"))
            if row_data['multi_parcelles'] == True:
                self.parent.liasse_table.setItem(row_number, 5, QTableWidgetItem("Oui"))
            else:
                self.parent.liasse_table.setItem(row_number, 5, QTableWidgetItem("Non"))            

            id_text = row_data['id']
            
            button_widget = QWidget()

            button_layout = QHBoxLayout(button_widget)
            button_layout.setAlignment(Qt.AlignLeft)
            button_layout.setContentsMargins(20, 0, 0, 0)

            icons_path = os.path.join(os.path.dirname(__file__), '..', '..', 'icons')

            btn_update = QPushButton()            
            btn_update.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'edit.png')
            btn_update.setIcon(QIcon(edit_icon_path))
            btn_update.clicked.connect(lambda checked, id_text=id_text, row_number=row_number: self.updateRow(id_text, row_number))
            btn_update.setFixedSize(25, 25)
            button_layout.addWidget(btn_update)

            btn_remove = QPushButton()
            btn_remove.setFlat(True)
            remove_icon_path = os.path.join(icons_path, 'mActionDeleteSelectedFeatures.png')
            btn_remove.setIcon(QIcon(remove_icon_path))
            btn_remove.clicked.connect(lambda checked, id_text=id_text: self.removeRow(id_text))
            btn_remove.setFixedSize(25, 25)
            button_layout.addWidget(btn_remove)

            self.parent.liasse_table.setCellWidget(row_number, 6, button_widget)            

            self.parent.liasse_table.item(row_number, 0).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.parent.liasse_table.item(row_number, 1).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.parent.liasse_table.item(row_number, 2).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.parent.liasse_table.item(row_number, 3).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.parent.liasse_table.item(row_number, 4).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.parent.liasse_table.item(row_number, 5).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)            

        if len(res) == 0:
            return False

        return True

    def save(self):
        selected_row_id = self.parent.id_storing.text()

        code = self.parent.liasse_code.text()
        description = self.parent.liasse_description.toPlainText()
        require = True if self.parent.liasse_required_yes.isChecked() else False
        type = self.parent.liasse_type.currentText()
        multiple = True if self.parent.liasse_multiparcelle.isChecked() else False
        duree = self.parent.liasse_duree.text()

        sql_getIdType = """
            SELECT id FROM type_liasse
             WHERE libelle = '{}'
        """.format(type)

        res_idType = self.db.selectAsArray(sql_getIdType)
        if len(res_idType) == 0:
            print('No type found')
            return False
        id_type = res_idType[0]['id']

        if selected_row_id:
            if self.parent.liasse_code.text() != "" and self.parent.liasse_description.toPlainText() != "":

                sql = """
                    UPDATE public."liasse"
                    SET "code" = {0}, "description" = {1}, "require" = {2}, "type" = {3}, "multi_parcelles" = {4}, "duree" = {5}
                    WHERE "id" = {6};
                """.format(self.db.asString(code),
                           self.db.asString(description), require,
                           self.db.asString(id_type), multiple, duree,
                           self.db.asString(selected_row_id))

                res = self.db.query(sql)
                if not res:
                    return False
                
                QMessageBox.information(None, "Succès", "Données modifiées avec succès!", QMessageBox.Ok)

                self.initForm()
                self.parent.liasse_table.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.parent.liasse_code.text() == "":
                    self.parent.liasse_code.setStyleSheet("border: 1px solid red;")
                elif self.parent.liasse_description.toPlainText() == "":
                    self.parent.liasse_description.setStyleSheet("border: 1px solid red;")

                return False
        else:
            if self.parent.liasse_code.text() != "" and self.parent.liasse_description.toPlainText() != "":
                sql = """
                    INSERT INTO liasse(
                    "code", "description", "require", "type", "multi_parcelles", duree)
                    VALUES ('{0}', '{1}', '{2}', '{3}', '{4}', {5})
                """.format(code, description, require, id_type, multiple, duree)

                res = self.db.query(sql)
                if not res:
                    return False
                
                QMessageBox.information(None, "Succès", "Données enregistrées avec succès!", QMessageBox.Ok)

                self.initForm()
                self.parent.liasse_table.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.parent.liasse_code.text() == "":
                    self.parent.liasse_code.setStyleSheet("border: 1px solid red;")
                elif self.parent.liasse_description.toPlainText() == "":
                    self.parent.liasse_description.setStyleSheet("border: 1px solid red;")

                return False
            
    def updateRow(self, id_text, row_number):
        code = self.parent.liasse_table.item(row_number, 0).text()
        type = self.parent.liasse_table.item(row_number, 1).text()
        description = self.parent.liasse_table.item(row_number, 2).text()
        duree = self.parent.liasse_table.item(row_number, 3).text()
        require = self.parent.liasse_table.item(row_number, 4).text()
        multiple = self.parent.liasse_table.item(row_number, 5).text()

        if not duree:
            duree = 0

        self.parent.id_storing.setText(id_text)
        self.parent.liasse_code.setText(code)        
        self.parent.liasse_description.setPlainText(description)
        self.parent.liasse_duree.setValue(int(duree))
        self.parent.liasse_required_yes.setChecked(require == 'Oui')
        self.parent.liasse_required_no.setChecked(require == 'Non')
        self.parent.liasse_multiparcelle.setChecked(True if multiple == 'Oui' else False)

        if len(type) == 0:
            print('No type found')
            return False

        sql_getIdType = """
            SELECT id FROM type_liasse
             WHERE libelle = '{}'
        """.format(type)

        res_idType = self.db.selectAsArray(sql_getIdType)
        id_type = res_idType[0]['id']

        sql_getLibelleType = """
            SELECT libelle FROM type_liasse
             WHERE id = {}
        """.format(id_type)

        res_libelleType = self.db.selectAsArray(sql_getLibelleType)
        libelle_type = res_libelleType[0]['libelle']

        self.parent.liasse_type.setCurrentText(libelle_type)
            
    def removeRow(self, id_text):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ces données ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            sql = """
                DELETE FROM public."liasse"
                WHERE id = '{0}'
            """.format(id_text)

            res = self.db.query(sql)
            if not res:
                return False  
            
            self.initForm()
            self.parent.liasse_table.setRowCount(0)
            self.loadData()
            
            return True

    def initForm(self):
        self.parent.id_storing.clear()
        self.parent.liasse_code.clear()
        self.parent.liasse_type.setCurrentIndex(0)
        self.parent.liasse_description.clear()
        self.parent.liasse_duree.setValue(0)
        self.parent.liasse_required_yes.setChecked(True)
        self.parent.liasse_multiparcelle.setChecked(False)
        for field_name, border_style in self.border_styles.items():
            getattr(self.parent, field_name).setStyleSheet(border_style)

        
        
