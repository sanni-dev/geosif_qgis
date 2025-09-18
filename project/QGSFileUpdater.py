import os
import json
import pathlib
import shutil

import xml.etree.ElementTree as ET
from ..config import Config
from project.utils.db import Db

class QGSFileUpdater:
    def __init__(self):
        self.config = Config()
        self.db = Db()

    def getDir(self):
        dir = os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF-V2")
        pathlib.Path(dir).mkdir(parents=True, exist_ok=True)
        return dir
    
    def getData(self):
        fileName = 'data_BL.json'
        if self.config.isAtelier() == True:
            fileName = 'data_AT.json'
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

    def update(self):
        directory = self.config.getProjectPath()
        file_outside_path = os.path.join(directory, 'geosifv2.qgs')
        file_inside_path = os.path.join(os.path.dirname(__file__), "..", "geosifv2.qgs")

        if not os.path.exists(file_outside_path):
            return False
        
        tree = ET.parse(file_outside_path)        

        root = tree.getroot()

        root.set('isFirstLoaded', 'true')
        tree.write(file_outside_path)

        shutil.copyfile(file_outside_path, file_inside_path)


        if self.db.isConnected():
            data = self.db.readParams()
            
        if data:
            dbname = data['dbname']
            host = data['host']
            port = data['port']
            user = data['user']
            password = data['password']
        else:
            return False

        keywords = [
            "dbname='{}'".format(dbname),
            "host={}".format(host),
            "port={}".format(port),
            "user='{}'".format(user),
            "password='{}'".format(password)
        ]

        replacements = [
            "dbname='{dbname}'",
            "host={host}",
            "port={port}",
            "user='{user}'",
            "password='{password}'"
        ]
                
        tree = ET.parse(file_inside_path)            

        for keyword, replacement in zip(keywords, replacements):
            tree_string = ET.tostring(tree.getroot(), encoding='unicode')
            tree_string = tree_string.replace(keyword, replacement)
            tree = ET.ElementTree(ET.fromstring(tree_string))

        tree.write(file_inside_path)

        return True