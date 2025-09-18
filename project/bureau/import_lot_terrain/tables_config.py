# -*- coding: utf-8 -*-

import os 
import json


class TablesConfig:
    
    def __init__(self, filename):
        self.filename = filename
    
    def getFilename(self):
        return self.filename

    def getRealPath(self):
        return os.path.join(os.path.dirname(__file__), 'repository', self.getFilename())

    def get(self):
        realpath = self.getRealPath()
        if not os.path.exists(realpath):
            print('file-config-not-found')
            return False
        
        try:
            with open(realpath) as f:
                dctData = json.load(f)
        except Exception as e:
            print(e)
            return False

        return dctData['tables']