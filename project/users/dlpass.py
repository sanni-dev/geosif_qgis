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
import requests

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialog, QMessageBox)

from ...project.utils.db import Db
from config import Config

FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(__file__), '..', '..', 'ui', 'users', 'dlpass.ui'))


class DialogAtUserPass(QDialog, FORM_CLASS):
    def __init__(self, geosif, id_user):
        """Constructor."""
        super(DialogAtUserPass, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.geosif = geosif
        self.id_user = id_user
        self.config = Config()
        self.setSignal()
        self.db = Db()

    def setSignal(self):
        self.btn_validepass_user.clicked.connect(self.updatePass)
        self.btn_cancelpass_user.clicked.connect(self.close)

    def closeEvent(self, event):
        self.close()

    def isValidForm(self):
        if self.mdp_user == "":
            self.showMessageBox('Veuillez entrer un mot de passe!')
            return False

        if self.confirm_mdp_user == "":
            self.showMessageBox('Veuillez confirmer votre mot de passe!')
            return False

        if self.mdp_user.text() != self.confirm_mdp_user.text():
            self.showMessageBox('Les mots de passes ne correspondent pas!')
            return False

        return True

    def updatePass(self):
        if self.isValidForm() == False :
            return False
        
        new_pass = self.mdp_user.text()
        
        response = requests.put(f'{str(self.config.getUrlWebservice())}users/change_password/{self.id_user}', data={
                    'new_password': new_pass
                    })
        
        if response.status_code == 200:
            self.showMessageBox('Mot de passe modifié avec succès!')
            self.close()
            return True
        else:
            self.showMessageBox('La modification mot de passe a échouée!')
            return False

    def showMessageBox(self, message):
        msgBox = QMessageBox()
        msgBox.setText(message)
        msgBox.exec_()







