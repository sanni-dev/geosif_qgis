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
import json

from project.utils.db import Db

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialogButtonBox, QDialog, QFileDialog)
from qgis.core import *
from qgis.gui import *
from qgis.core import Qgis

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'connexion', 'connexion_dialog.ui'))


class connexionDialog(QDialog, FORM_CLASS):

        def __init__(self, parent):
            """Constructor."""
            super(connexionDialog, self).__init__(None)
            # Set up the user interface from Designer.
            # After setupUI you can access any designer object by doing
            # self.<objectname>, and you can use autoconnect slots - see
            # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
            # #widgets-and-dialogs-with-auto-connect
            self.setupUi(self)
            self.parent = parent
            self.db = Db()
            self.setSignal()

        def showDialog(self):
            if self.parent.config.getMode() == "DEV":
                self.txt_user.setText("demo")
                self.txt_password.setText("demo")

            self.exec_()

        def setSignal(self):
            self.btnok.clicked.connect(self.connect)
            self.btncancel.clicked.connect(self.closeConnexionDialog)

        def connect(self):
            try:
                if self.isAllowedUser():
                    self.parent.btn_connexion.setEnabled(False)
                    self.parent.btn_connexion.setVisible(False)
                    self.parent.btn_disconnect.setEnabled(True)
                    self.parent.btn_disconnect.setVisible(True)
                    self.parent.runOutilsDialog()
                    self.parent.setAllowedButtons()
                    self.close()
                    return True
                else:
                    self.parent.iface.messageBar().pushMessage(u"Login ou mot de passe erroné", level=Qgis.Critical, duration=5)
                    return False
            except:
                self.parent.iface.messageBar().pushMessage(f"Erreur lors de la connexion à la base de données", level=Qgis.Critical, duration=5)
                return False
            
        def getUserIdGroup(self, id_user):
            sql = """
                SELECT groupe_id FROM user_groupe
                WHERE user_id = %s
            """% (id_user)

            res = self.db.selectAsArray(sql)

            if not res:
                return False
            
            return res[0]['groupe_id']

        def isAllowedUser(self):
            login = self.txt_user.text()
            password = self.txt_password.text()
            urlws = self.parent.config.getUrlWebservice()

            payload = {
                "username": login,
                "password": password
            }
            headers = {
                "Content-Type": "application/json"
            }
            url = f"%susers/login" % urlws

            response = requests.post(url, data=json.dumps(payload), headers=headers)
            if "access" in response.json().keys():
                # get user infos
                url_user = f"%susers/user" % urlws
                headers_user = {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer"+" "+response.json()['access']
                }

                user_infos = requests.get(url_user,headers=headers_user)
                user_infos = user_infos.json()
                user_infos['token'] = response.json()['access']

                user_id_group = self.getUserIdGroup(user_infos['id'])
                user_infos['id_groupe'] = user_id_group

                self.parent.config.storageUserData(user_infos)
                return True
            return False
        
        def closeEvent(self, event):
            pass
        
        def closeConnexionDialog(self):
            self.close()


        