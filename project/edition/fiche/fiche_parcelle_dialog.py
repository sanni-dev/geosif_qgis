# -*- coding: utf-8 -*-
import os

from qgis.PyQt import uic, QtWidgets
from PyQt5.QtWidgets import QMessageBox
        
pluginPath = os.path.split(os.path.dirname(__file__))[0]

# This loads your .ui file so that PyQt can populate your plugin with the elements from Qt Designer
WIDGET, BASE = uic.loadUiType(os.path.join(pluginPath, '..', '..', 'ui', 'edition', 'fiche', 'fiche_parcelle.ui'))

from .parcelle import FicheParcelle


class FicheParcelleDialog(QtWidgets.QDialog, WIDGET):

    def __init__(self, oldIdParcelle, callback):
        super(FicheParcelleDialog, self).__init__(None)
        self.setupUi(self)
        
        self.oldIdParcelle = oldIdParcelle
        self.callback = callback

        self.setSignal()
    
    def getOldIdParcelle(self):
        return self.oldIdParcelle
    
    def setSignal(self):
        self.btn_save.clicked.connect(self.onSave)
        self.btn_cancel.clicked.connect(self.close)

    def formatString(self, val):
        return val.strip()
    
    def getNewIdParcelle(self):
        return self.id_parcelle.text()
    
    def isValid(self):
        newId = self.formatString(self.getNewIdParcelle())
        if not newId:
            self.showInfo("Veuillez renseigner l'identifiant de la parcelle.")
            return False
        
        return True
    
    def onSave(self):
        if not self.isValid():
            return 
        
        oFicheParcelle = FicheParcelle(self.formatString(self.getOldIdParcelle()))
        
        res = oFicheParcelle.update({
            "id": self.formatString(self.getNewIdParcelle())
        })

        if not isinstance(res, dict):
            self.showError("Erreur inattendue. Veuillez contacter un responsable.")
            return
        
        if res["success"]:
            self.showInfo("Identifiant enregistré avec succès.")
            self.callback(self.getNewIdParcelle())
            self.close()
        else:    
            self.showError("Erreur inattendue. {}.".format(res["msg"]))

    def showError(self, msg=""):
        QMessageBox.warning(None, "Erreur", msg,QMessageBox.Ok)
    
    def showInfo(self, msg=""):
        QMessageBox.information(None, "Information", msg, QMessageBox.Ok)
