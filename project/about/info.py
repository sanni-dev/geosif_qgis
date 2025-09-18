# -*- coding: utf-8 -*-

import os 
import json


class Info:

    file = 'about.json'

    def __init__(self, plugin_dir):
        self.plugin_dir = plugin_dir
    
    def get(self):
        dctData = self.read()
        if not dctData:
            return ''
        
        data = "Version : %s" % (
            self.getValueOfKey(dctData, 'version')
        )

        return data  
    
    def read(self):
        path = os.path.join(self.plugin_dir, self.file)
        if not os.path.exists(path):
            return False

        content = '' 
        
        try:
            with open(path, 'r') as file:
                content = file.read()

            dctData = json.loads(content)
        except:
            return False
        
        return dctData if dctData else False
    
    def getValueOfKey(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() and dctData[key] else ''