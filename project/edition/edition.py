 # -*- coding: utf-8 -*-

from PyQt5.QtWidgets import QMessageBox

from qgis.core import *
from qgis.gui import *

from project.creation_lot.creation_lot import CreationLot
from project.creation_parcelle.creation_parcelle import CreationParcelle
from project.creation_point.creation_point import CreationPoint

class Edition:

    def __init__(self, outilsDockwidget):
        self.outilsDockwidget = outilsDockwidget

        self.oCreationLot = CreationLot(self)
        self.oCreationParcelle = CreationParcelle(self)
        self.oCreationPoint = CreationPoint(self)

    def getOutilsDockwidget(self):
        return self.outilsDockwidget
    
    def setSignal(self):
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.btn_edit_commits.clicked.connect(self.btn_edit_commits_click) 
        outilsDockwidget.btn_edit_cancel.clicked.connect(self.btn_edit_cancel_click) 
        outilsDockwidget.btn_parcelle.clicked.connect(self.btn_parcelle_click)
        outilsDockwidget.btn_point.clicked.connect(self.btn_point_click)
        outilsDockwidget.btn_lot.clicked.connect(self.btn_lot_click)

        self.oCreationLot.setSignal()
        self.oCreationParcelle.setSignal()
        self.oCreationPoint.setSignal()

    def btn_edit_commits_click(self):
        self.edit_commits_click(True)
    
    def edit_commits_click(self,confirm):
        commit=False
        if confirm==True:
            buttonReply = QMessageBox.question(self.getOutilsDockwidget(), 'Geosif', "Etes vous sûre de vouloir valider les modifications?", QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
            if buttonReply == QMessageBox.Yes:
                commit=True
        else:    
            commit=True

        if commit==True:
            self.oCreationLot.commitChanges()
            self.oCreationParcelle.commitChanges()
            self.oCreationPoint.commitChanges()

            self.removeLayerFilter()

            self.hide_buttons_creation()

    def btn_edit_cancel_click(self):
        buttonReply = QMessageBox.question(self.getOutilsDockwidget(), 'Geosif', "Etes vous sûre de vouloir annuler les modifications?", QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if buttonReply == QMessageBox.Yes:
            self.oCreationLot.rollBackChanges()
            self.oCreationParcelle.rollBackChanges()
            self.oCreationPoint.rollBackChanges()

            self.hide_buttons_creation()

    def hide_buttons_creation(self):
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.qw_add_lot.hide()
        outilsDockwidget.qw_add_parcelle.hide()
        outilsDockwidget.qw_add_point.hide()
        outilsDockwidget.btn_edit_commits.hide()
        outilsDockwidget.btn_edit_cancel.hide()

        outilsDockwidget.btn_lot.setChecked(False)
        outilsDockwidget.btn_parcelle.setChecked(False)
        outilsDockwidget.btn_point.setChecked(False)
        outilsDockwidget.btn_controle.setChecked(False)

        outilsDockwidget.btn_lot.setEnabled(True)
        outilsDockwidget.btn_parcelle.setEnabled(True)
        outilsDockwidget.btn_point.setEnabled(True)
        outilsDockwidget.btn_controle.setEnabled(True)
        outilsDockwidget.btn_mActionMultiEdit_parcelle.setVisible(False)
        outilsDockwidget.btn_mActionMultiEdit_point.setVisible(False)
    
    def btn_lot_click(self):
        outilsDockwidget = self.getOutilsDockwidget()
        self.hide_buttons_creation()
        outilsDockwidget.btn_lot.setChecked(True)

        outilsDockwidget.btn_lot.setEnabled(True)
        outilsDockwidget.btn_parcelle.setEnabled(False)
        outilsDockwidget.btn_point.setEnabled(False)
        outilsDockwidget.btn_controle.setEnabled(False)

        outilsDockwidget.qw_add_lot.show()
        outilsDockwidget.btn_edit_commits.show()
        outilsDockwidget.btn_edit_cancel.show()

        self.oCreationLot.setLayer()
        self.oCreationLot.initiliaze()

    def btn_parcelle_click(self):
        outilsDockwidget = self.getOutilsDockwidget()
        self.hide_buttons_creation()
        outilsDockwidget.btn_parcelle.setChecked(True)
        outilsDockwidget.btn_lot.setEnabled(False)
        outilsDockwidget.btn_parcelle.setEnabled(True)
        outilsDockwidget.btn_point.setEnabled(False)
        outilsDockwidget.btn_controle.setEnabled(False)
        outilsDockwidget.qw_add_parcelle.show()
        outilsDockwidget.btn_edit_commits.show()
        outilsDockwidget.btn_edit_cancel.show()

        self.oCreationParcelle.setLayer()
        self.oCreationParcelle.setParcelleEditable()

    def btn_point_click(self):
        outilsDockwidget = self.getOutilsDockwidget()
        self.hide_buttons_creation()
        outilsDockwidget.btn_point.setChecked(True)
        outilsDockwidget.btn_lot.setEnabled(False)
        outilsDockwidget.btn_parcelle.setEnabled(False)
        outilsDockwidget.btn_point.setEnabled(True)
        outilsDockwidget.btn_controle.setEnabled(False)
        
        outilsDockwidget.qw_add_point.show()
        outilsDockwidget.btn_edit_commits.show()
        outilsDockwidget.btn_edit_cancel.show()

        self.oCreationPoint.loadComboTableFonctionnelle()
    
    def initiliaze(self):
        self.hide_buttons_creation()
        
        self.oCreationParcelle.initiliaze()
        self.oCreationLot.initiliaze()
        self.oCreationPoint.initiliaze()
    
    def removeLayerFilter(self):
        outilsDockwidget = self.getOutilsDockwidget()

        if outilsDockwidget.btn_lot.isChecked():
            self.oCreationLot.removeLayerFilter()
        elif outilsDockwidget.btn_parcelle.isChecked():
            self.oCreationParcelle.removeLayerFilter()
        elif outilsDockwidget.btn_point.isChecked():
            self.oCreationPoint.removeLayerFilter()