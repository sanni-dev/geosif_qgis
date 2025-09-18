# -*- coding: utf-8 -*-

import os
import pathlib
import csv


class Csv:

    def __init__(self):
        pass

    def write(self, pathFile, lstFields, lstData):
        with open(pathFile, 'w', newline='') as f:
            if not lstFields:
                return False

            writer = csv.DictWriter(f, fieldnames=lstFields, delimiter=";")
            writer.writeheader()

            if not lstData:
                return True

            for dctData in lstData:
                writer.writerow(dctData)
        
        return True
    
    def read(self, pathCsv):
        with open(pathCsv, 'r', newline='') as f:
            reader = csv.DictReader(f, quoting=csv.QUOTE_ALL, skipinitialspace=True, delimiter=";")
            return list(reader)


class UtilCsv :

    def __init__(self, filepath):
        if os.path.exists(filepath) == False :
            self.createFilename(filepath)
            self.bAdd = False
        else :
            self.csvfile = open(filepath, 'a', newline='')
            self.bAdd = True

    def addInFile(self, data):
        self.addData(data)

    def createFilename(self, filepath):
        folderCsv = os.path.dirname(filepath)
        pathlib.Path(folderCsv).mkdir(parents=True, exist_ok=True)
        self.csvfile = open(filepath, 'w+', newline='')

    def getHeader(self, data):
        return list(data.keys())

    def getData(self, data):
        return list(data.values())

    def addData(self, aList):
        if aList == False:
            return False

        fieldnames = self.getHeader(aList[0])
        writer = csv.DictWriter(self.csvfile, fieldnames, '', 'raise', excel_semicolon)
        if self.bAdd == False :
            writer.writeheader()

        writer.writerows(aList)

        return True

    def close(self):
        self.csvfile.close()

class excel_semicolon(csv.excel):
    delimiter = ';'


