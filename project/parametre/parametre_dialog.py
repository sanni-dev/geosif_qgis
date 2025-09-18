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
import json
import pathlib

from functools import partial
from project.utils.util import Util

from os.path import (
    expanduser
)

from PyQt5 import uic
from PyQt5.QtWidgets import (
    QDialog,
    QFileDialog,
    QMessageBox,
    QApplication
)
from PyQt5.QtCore import (
    QRegExp,
    Qt
) 
from PyQt5.QtGui import (
    QRegExpValidator,
    QIcon  
)


from .table.table import TableParametre
from .parametre_application import ApplicationParametre 
from .liasse import LiasseParametre
from .parametre_bdd import BddParametre
from .parametre_error import ErrorParametre
from .statut_liasse import StatutLiasseParametre

# from .bdd import BddParametre

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'parametre', 'parametre_dialog.ui'))


class ParametreDialog(QDialog, FORM_CLASS):

    def __init__(self, parent=None):
        """Constructor."""
        super(ParametreDialog, self).__init__(None)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)    

        self.parent = parent
        self.util = Util()

        self.oBddParametre = BddParametre(self)
        self.oApplicationParametre = ApplicationParametre(self)
        self.oTableParametre = TableParametre(self)
        self.oLiasseParametre = LiasseParametre(self)
        self.oErrorParametre = ErrorParametre(self)
        self.oStatutLiasse = StatutLiasseParametre(self)
        
        self.setSignal()
        self.addFieldsFilter()

        self.tabWidget.removeTab(self.tabWidget.indexOf(self.path))
        #self.tabWidget.removeTab(self.tabWidget.indexOf(self.error))

    def onSave(self):
        #bInitExist = self.isExist()
        current_widget = self.tabWidget.currentWidget()

        self.setLoadingCursor()
        
        if current_widget.objectName() == 'bdd':
            self.oBddParametre.save()
        else :
            self.oApplicationParametre.save()
            self.parent.outilsDockwidget.setBtnSuperficieText()

        self.oErrorParametre.save()
        
        self.setNormalCursor()

        lstError = self.getError()
        if not lstError:
            self.showMessage('Paramètres enregistrés avec succès.')
            # self.close()
            #self.hideBtnParametre(bInitExist)
            return
        
        self.showError(lstError)
        
    def setSignal(self):
        self.tabWidget.currentChanged.connect(self.onTabChange)        

        self.btn_save.clicked.connect(self.onSave)
        self.btn_cancel.clicked.connect(self.close)

        self.app_btn_choose_dir_atelier.clicked.connect(partial(self.onChooseDir, self.app_dir_atelier))
        self.app_btn_choose_dir_bureau.clicked.connect(partial(self.onChooseDir, self.app_dir_bureau))
        self.app_btn_choose_qgis_dir_atelier.clicked.connect(partial(self.onChooseQGISFile, self.qgis_dir_atelier))

        self.choose_dir_temp.clicked.connect(partial(self.onChooseDir, self.rep_temp))
        self.choose_dir_lot_at.clicked.connect(partial(self.onChooseDir, self.rep_lot_at))
        self.choose_dir_lot_bl.clicked.connect(partial(self.onChooseDir, self.rep_lot_bl))
        
        self.app_radio_bureau.clicked.connect(self.updateWidgetVisibility)
        self.app_radio_atelier.clicked.connect(self.updateWidgetVisibility)
        
        self.oTableParametre.setSignal()
        self.oApplicationParametre.setSignal()
        self.oLiasseParametre.setSignal()
        self.oBddParametre.setSignal()
        self.oStatutLiasse.setSignal()

    def showDialog (self):
        self.oTableParametre.initParams()
        self.oBddParametre.initParams()
        self.oApplicationParametre.initParams()
        self.oErrorParametre.initParams()

        self.updateWidgetVisibility()
        
        self.show()

    def updateWidgetVisibility(self):
        if self.app_radio_atelier.isChecked():
            self.widget_qgis_pour_cf.show()
        elif self.app_radio_bureau.isChecked():
            self.widget_qgis_pour_cf.hide()

    def onChooseQGISFile(self, field):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Veuillez choisir un fichier",
            expanduser("~"),
            "QGIS Files (*.qgs)"
        )

        if not file_path:
            return

        self.setValueLineEdit(field, file_path)

    def onChooseDir (self, field):
        dir = QFileDialog.getExistingDirectory( self, 
                                                u"Veuillez choisir le répertoire", 
                                                expanduser("~"), 
                                                QFileDialog.ShowDirsOnly)

        if not dir:
            return       

        dir += self.getDirectorySeparator()
        self.setValueLineEdit(field, dir)

    def getFieldLimitSuperficie(self):
        return self.limit_superficie

    def addFieldsFilter(self):
        self.util.filterFloat(self.getFieldLimitSuperficie())
    
    def getDirectorySeparator(self):
        return '/'
    
    def showError (self, lstError):
        strMessage = '' 

        for dctError in lstError:
            for title, error in dctError.items():
                strMessage += '<br />%s : <br />' % title
                strMessage += '&nbsp;&nbsp;&nbsp;&nbsp;- %s' % '<br/>&nbsp;&nbsp;&nbsp;&nbsp;- '.join(error)

        QMessageBox.warning(self, 
                                "Erreur", strMessage, 
                                QMessageBox.Ok)  

    def showMessage (self, message):
        QMessageBox.information(self, 
                                "Information", message, 
                                QMessageBox.Ok)

    def isExist(self):
        return (self.oBddParametre.isExist() and self.oApplicationParametre.isExist() and self.oErrorParametre.isExist())
    
    def setLoadingCursor(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)

    def setNormalCursor(self):
        QApplication.restoreOverrideCursor()

    def hideBtnParametre(self, bInitExist):
        if bInitExist:
            return
            
        self.getParent().hideBtnParametre(not self.isExist())

    def getErrorParamBdd (self):
        return self.oBddParametre.getError()
    
    def getErrorParamAppAndChemin (self):
        return self.oApplicationParametre.getError()
    
    def getErrorParamError (self):
        return self.oErrorParametre.getError()
    
    def getError(self):
        lstError = []

        lstErrorBdd = self.getErrorParamBdd()
        if lstErrorBdd:
            lstError.append({"Base de données": lstErrorBdd})

        lstErrorAppChemin = self.getErrorParamAppAndChemin()
        if lstErrorAppChemin:
            lstError.extend(lstErrorAppChemin)

        lstErrorParamError = self.getErrorParamError()
        if lstErrorParamError:
            lstError.extend(lstErrorParamError)
            
        return lstError
    
    def setValueLineEdit(self, field, value):
        field.setText(str(value).strip()) 

    def setValueComboBox(self, field, value):
        field.setCurrentText(value)
    
    def getValueLineEdit(self, field):
        return field.text().strip()
    
    def getKeyValue(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() else ""
    
    def getDir(self):
        dir = os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF-V2")
        pathlib.Path(dir).mkdir(parents=True, exist_ok=True)
        return dir
    
    def read(self, fileName):
        filePath = os.path.join(self.getDir(), fileName)
        if not os.path.exists(filePath) :
            return False

        params = ""
        
        file = open(filePath, "r")
        if not file:
            return False
        
        for line in file:
            params += line
        
        file.close()

        try:
            dctData = json.loads(params)
        except Exception as e:
            return False
        
        return dctData

    def write(self, fileName, data):
        try:
            data = json.dumps(data, ensure_ascii=False, indent=4)

            file = open(os.path.join(self.getDir(), fileName), "w")
            if not file:
                return False
            file.write(data)
            file.close()
        except Exception as e:
            return False

        return True

    def getParent(self):
        return self.parent     

    def onTabChange(self, positionTab):
        current_widget = self.tabWidget.currentWidget()
        if current_widget.objectName() in ["tables", "tabLiasse", "tabsStatutLiasse"]:
            self.widget_field_required.hide()
            self.widget_btns.hide()
        else:
            self.widget_field_required.show()
            self.widget_btns.show()

    def getListError(self):
        return self.oErrorParametre.getDataError()
