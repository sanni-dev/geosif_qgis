# -*- coding: utf-8 -*-
"""
/***************************************************************************
 parametre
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

class ApplicationParametre:
    
    mode_dev = 'DEV'
    mode_prod = 'PROD'

    type_bureau = 'bureau'
    type_atelier = 'atelier'

    def __init__(self, parent=None):
        self.parent = parent
        self.error = []

    def getParent(self):
        return self.parent
    
    def getError(self):
        return self.error

    def addError(self, error):
        self.error.append(error)
    
    def initError(self):
        self.error = []

    def setSignal(self):
        parent = self.getParent()        
        parent.app_radio_atelier.clicked.connect(lambda: self.setCurrentIndexStackedWidget(0))
        parent.app_radio_atelier.clicked.connect(lambda: self.setRepLotIndexStackedWidget(1))
        parent.app_radio_bureau.clicked.connect(lambda: self.setCurrentIndexStackedWidget(1))
        parent.app_radio_bureau.clicked.connect(lambda: self.setRepLotIndexStackedWidget(0))

    def initParams(self):
        self.dctParams = self.read()

        self.setValueForm()
    
    def getFileName(self):
        return 'application.json'
    
    def write(self):
        return self.getParent().write(self.getFileName(), self.getData())
    
    def read(self):
        return self.getParent().read(self.getFileName())
    
    def setValueLineEdit(self, field, value):
        self.getParent().setValueLineEdit(field, value)

    def setValueComboBox(self, field, value):
        self.getParent().setValueComboBox(field, value)
    
    def getValueLineEdit(self, field):
        return self.getParent().getValueLineEdit(field)

    def getKeyValue(self, dctData, key):
        return self.getParent().getKeyValue(dctData, key)

    def getValueCombo(self, cmb):
        return cmb.itemData(cmb.currentIndex())
    
    def getValueComboBox(self, cmb):
        return cmb.currentText()

    def verifFormApplication(self):
        msgError = self.getMessageError()
        parent = self.getParent()

        lstFields = []

        if parent.app_radio_atelier.isChecked():
            lstFields = [
                parent.app_dir_atelier,
                parent.app_url_webapp_atelier,
                parent.app_url_backend_atelier,
            ]
        elif parent.app_radio_bureau.isChecked():
            lstFields = [
                parent.app_dir_bureau,
                parent.app_url_webapp_bureau,
                parent.app_url_backend_bureau,
            ]

        if not self.verifRequiredLineEdit(lstFields):
            self.addError(msgError)
            return False
    
    def getMessageError(self):
        return "Veuillez remplir les champs obligatoires"
    
    def verifRequiredLineEdit(self, lstFields):
        for field in lstFields:
            if not self.getValueLineEdit(field):
                return False 
        
        return True

    def save(self):
        lstError = [] 

        self.initError()
        self.verifFormApplication() 
        lstErrorApp = self.getError()
        if lstErrorApp:
            lstError.append({
                "Application" : lstErrorApp
            })

        self.initError()
        lstErrorPath = self.getError()
        if lstErrorPath:
            lstError.append({
                "Chemin" : lstErrorPath
            })
        
        if lstError:
            self.error = lstError
            return 
        
        if not self.write():
            self.error = [{
                "Application & chemin" : ["Erreur lors de l'enregistrement"]
            }]

    def getData(self):
        parent = self.getParent()

        dctData = self.getParams()
        if not (dctData and isinstance(dctData, dict)):
            dctData = {}

        dctData["mode"] = self.getMode()
        dctData["type"] = self.getType()
        dctData["dir_atelier"] = self.getValueLineEdit(parent.app_dir_atelier)
        dctData["dir_bureau"] = self.getValueLineEdit(parent.app_dir_bureau)
        dctData["url_web_app_atelier"] = self.getValueLineEdit(parent.app_url_webapp_atelier)
        dctData["url_web_app_bureau"] = self.getValueLineEdit(parent.app_url_webapp_bureau)        
        dctData["url_django_atelier"] = self.getValueLineEdit(parent.app_url_backend_atelier)
        dctData["url_django_bureau"] = self.getValueLineEdit(parent.app_url_backend_bureau)
        dctData["cols_pdf"] = self.getValueComboBox(parent.cols_pdf)
        dctData["dir"] = self.getValueLineEdit(parent.rep_temp)
        dctData["qgis_dir_atelier"] = self.getValueLineEdit(parent.qgis_dir_atelier)
        dctData["limit_superficie"] = self.getValueLineEdit(parent.limit_superficie)
        dctData["dir_lot_at"] = self.getValueLineEdit(parent.rep_lot_at)
        dctData["dir_lot_bl"] = self.getValueLineEdit(parent.rep_lot_bl)

        dctPath = self.getKeyValue(dctData, "path")
        if not (dctPath and isinstance(dctPath, dict)):
            dctPath = {}

        dctPath["dir_data"] = self.getValueLineEdit(parent.path_dir_data)
        dctPath["dir_batch"] = self.getValueLineEdit(parent.path_dir_batch)

        dctData["path"] = dctPath

        return dctData
    
    def isExist(self):
        path =  os.path.join(self.getDir(), self.getFileName()) 
        return os.path.exists(path)

    def getDir(self):
        return self.getParent().getDir()
    
    def getParams(self):
        return self.dctParams 

    def setValueForm(self):
        parent = self.getParent()
        
        dctParams = self.getParams()

        lstFields = [
            parent.app_dir_atelier,
            parent.app_dir_bureau,
            parent.app_url_webapp_atelier,
            parent.app_url_webapp_bureau,
            parent.app_url_backend_atelier,
            parent.app_url_backend_bureau,
            parent.rep_temp,
            parent.qgis_dir_atelier,
            parent.limit_superficie,
            parent.rep_lot_at,
            parent.rep_lot_bl,
        ]

        lstValues = [
            self.getKeyValue(dctParams, 'dir_atelier'),
            self.getKeyValue(dctParams, 'dir_bureau'),
            self.getKeyValue(dctParams, 'url_web_app_atelier'),
            self.getKeyValue(dctParams, 'url_web_app_bureau'),
            self.getKeyValue(dctParams, 'url_django_atelier'),
            self.getKeyValue(dctParams, 'url_django_bureau'),
            self.getKeyValue(dctParams, 'dir'),
            self.getKeyValue(dctParams, 'qgis_dir_atelier'),
            self.getKeyValue(dctParams, 'limit_superficie'),
            self.getKeyValue(dctParams, 'dir_lot_at'),
            self.getKeyValue(dctParams, 'dir_lot_bl'),
        ]

        for i, value in enumerate(lstValues):
            self.setValueLineEdit(lstFields[i], value)

        self.setValueMode(self.getKeyValue(dctParams, 'mode')) 
        self.setValueType(self.getKeyValue(dctParams, 'type'))
        self.setValueComboBox(parent.cols_pdf, self.getKeyValue(dctParams, 'cols_pdf'))
    
    def getMode(self):
        return self.mode_dev if self.isModeDev() else self.mode_prod     
    
    def isModeDev(self):
        return self.getParent().app_radio_mode_dev.isChecked()
    
    def getUrlStackedWidget(self):
        return self.getParent().app_url_stackedWidget
    
    def getRepLotStackedWidget(self):
        return self.getParent().rep_lot_stackedWidget
    
    def setCurrentIndexStackedWidget(self, index):
        self.getUrlStackedWidget().setCurrentIndex(index)

    def setRepLotIndexStackedWidget(self, index):
        self.getRepLotStackedWidget().setCurrentIndex(index)
    
    def setValueMode(self, mode):
        if not mode:
            mode = self.mode_dev
        
        parent = self.getParent()
        parent.app_radio_mode_prod.setChecked((mode == self.mode_prod))
        parent.app_radio_mode_dev.setChecked((mode == self.mode_dev))
    
    def isTypeBureau(self):
        return self.getParent().app_radio_bureau.isChecked()

    def getType(self):
        return self.type_bureau if self.isTypeBureau() else self.type_atelier 
    
    def setValueType(self, type):
        if not type:
            type = self.type_bureau
        
        parent = self.getParent()
        parent.app_radio_bureau.setChecked((type == self.type_bureau))
        parent.app_radio_atelier.setChecked((type == self.type_atelier))
        
        if type == self.type_bureau :
            self.setCurrentIndexStackedWidget(1)
            self.setRepLotIndexStackedWidget(0)
        else :
            self.setCurrentIndexStackedWidget(0)
            self.setRepLotIndexStackedWidget(1)
        