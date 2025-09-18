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
    QMessageBox,
    QHeaderView
)

from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt

class StatutLiasseParametre:

    def __init__(self, parent=None):  
        self.parent = parent
        self.db = Db()

        # self.border_styles = {
        #     'liasse_code': self.parent.liasse_code.styleSheet(),
        #     'liasse_description': self.parent.liasse_description.styleSheet(),
        # }
        
    def setSignal(self):
        self.loadData()
        # self.getComboType()
        self.parent.id_storing_statut.clear()
        # self.parent.liasse_required_yes.setChecked(True)
        self.parent.btn_save_statut.clicked.connect(self.save)
        self.parent.btn_cancel_statut.clicked.connect(self.initForm)

    def loadData(self):
        sql = """
            SELECT * FROM statut_liasse
        """

        res = self.db.selectAsArray(sql)       
        
        # self.parent.table_statut.setColumnWidth(0, 75)
        oHeader = self.parent.table_statut.horizontalHeader()
              
        oHeader.setSectionResizeMode(0, QHeaderView.Stretch)
        oHeader.setSectionResizeMode(1, QHeaderView.ResizeToContents) 

        for row_number, row_data in enumerate(res):
            self.parent.table_statut.insertRow(row_number)
            self.parent.table_statut.setItem(row_number, 0, QTableWidgetItem(str(row_data['type'])))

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

            self.parent.table_statut.setCellWidget(row_number, 1, button_widget)

            self.parent.table_statut.item(row_number, 0).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)


    def updateRow(self, id_text, row_number):
        code = self.parent.table_statut.item(row_number, 0).text()

        self.parent.id_storing_statut.setText(id_text)
        self.parent.type_statut.setText(code)   

    def removeRow(self, id_text):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ces données ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            sql = """
                DELETE FROM public."statut_liasse"
                WHERE id = '{0}'
            """.format(id_text)

            res = self.db.query(sql)
            if not res:
                return False  
            
            self.initForm()
            self.parent.table_statut.setRowCount(0)
            self.loadData()
            
            return True


    def initForm(self):
        self.parent.id_storing_statut.clear()
        self.parent.type_statut.clear()

    def save(self):
        selected_row_id = self.parent.id_storing_statut.text()
        print("id stor: ",selected_row_id)

        code = self.parent.type_statut.text()
        print("code: ",code)

        if selected_row_id:
            if self.parent.type_statut.text() != "":

                sql = """
                    UPDATE public."statut_liasse"
                    SET "type" = '{0}'
                    WHERE "id" = '{1}';
                """.format(code, selected_row_id)

                res = self.db.query(sql)
                if not res:
                    return False
                
                QMessageBox.information(None, "Succès", "Données modifiées avec succès!", QMessageBox.Ok)

                self.initForm()
                self.parent.table_statut.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.parent.type_statut.text() == "":
                    self.parent.type_statut.setStyleSheet("border: 1px solid red;")

                return False
        else:
            if self.parent.type_statut.text() != "":
                sql = """
                    INSERT INTO public.statut_liasse(
                    "type")
                    VALUES ('{0}')
                """.format(code)

                res = self.db.query(sql)
                if not res:
                    return False
                
                QMessageBox.information(None, "Succès", "Données enregistrées avec succès!", QMessageBox.Ok)

                self.initForm()
                self.parent.table_statut.setRowCount(0)
                self.loadData()

                return True
            else:
                if self.parent.type_statut.text() == "":
                    self.parent.type_statut.setStyleSheet("border: 1px solid red;")

                return False