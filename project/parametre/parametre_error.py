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
import json

from .param_error.error_table import ErrorTable
from config import Config


class ErrorParametre:

    filename = "gestion_error.json"
    defaultFile = "repository/param_error/default.json"

    def __init__(self, parent=None):
        self.parent = parent
        self.oErrorTable = ErrorTable(self)
        self.config = Config()
        self.error = []
        self.setBufferError()

    def getParent(self):
        return self.parent
    
    def getError(self):
        return self.error

    def addError(self, error):
        self.error.append(error)
    
    def initError(self):
        self.error = []

    def loadTable(self):
        self.oErrorTable.setData(self.getDataError())
        self.oErrorTable.load()

    def getDataError(self):
        dataError = self.read()

        if not dataError:
            dataError = self.getDefaultDataError()
            return dataError['data'] if isinstance(dataError, dict) and 'data' in dataError.keys() else []

        mergedData = self.mergeDefaultConfigToValueConfig(self.getDefaultDataError(), dataError)
        
        return mergedData.get('data', []) if isinstance(mergedData, dict) else []
    
    def mergeDefaultConfigToValueConfig(self, defaultconfig, valueError):
        default_data = defaultconfig.get('data', [])
        existing_codes = set(item['code'] for item in valueError.get('data', []))

        for item in default_data:
            if item['code'] not in existing_codes:
                valueError['data'].append(item)

        # path_dir_config = self.config.getDirConfig()
        # path_gestion_error = os.path.join(path_dir_config, self.getFileName())

        # if not os.path.exists(path_gestion_error):
        #     return False
        #
        # with open(path_gestion_error, 'w') as file:
        #     json.dump(valueError, file, indent=4, ensure_ascii=False)

        return valueError
    
    def getBufferError(self):
        bufferError = self.read()
        if not bufferError:
            bufferError = self.getDefaultDataError()
        
        return bufferError['buffer'] if isinstance(bufferError, dict) and 'buffer' in bufferError.keys() else "0.0"
    
    def setBufferError(self):
        buffer_str = self.getBufferError().replace(',', '.')
        self.buffer = float(buffer_str)
        self.getParent().ctrl_buffer.setValue(self.buffer)
    
    def getDefaultDataError(self):
        filePath = self.getDefaultFile()
        if not os.path.exists(filePath):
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

    def getFileName(self):
        return self.filename
    
    def write(self):
        lstData = self.getData() 
        if not lstData:
            return False

        return self.getParent().write(self.getFileName(), {'data': lstData, 'buffer': self.getParent().ctrl_buffer.text()})
    
    def getData(self):
        return self.oErrorTable.getData()
    
    def read(self):
        return self.getParent().read(self.getFileName())

    def save(self):
        self.initError() 

        if not self.write():
            self.error = [{
                "Gestion des erreurs" : ["Erreur lors de l'enregistrement"]
            }]        

    def initParams(self):
        self.loadTable() 
    
    def getDefaultFile(self):
        dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(dir, self.defaultFile)
    
    def isExist(self):
        path =  os.path.join(self.getDir(), self.getFileName()) 
        return os.path.exists(path)

    def getDir(self):
        return self.getParent().getDir()