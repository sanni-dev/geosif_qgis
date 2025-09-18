from qgis.PyQt.QtWidgets import QMessageBox
from qgis.core import ( QgsDataSourceUri, QgsVectorLayer, QgsProject, QgsMapLayer, QgsLayerTreeLayer)
from project.utils.db import Db
import os

class LayerFolderLocation:
    table = "folder_location_geom"
    nameLayer = "Dossier location"
    qmlPathFile = "qml/folder_location.qml"

    def __init__(self, geosif):
        self.geosif = geosif
        self.db = Db()
        self.map = QgsProject.instance()

    def setIface(self, iface):
        self.iface = iface


    def getLayerLocation(self):
        for vlayer in self.map.mapLayers().values(): 
            if vlayer.type() != QgsMapLayer.VectorLayer:
                continue 
            
            if vlayer.name() == self.nameLayer : 
                return vlayer
                
        return None 
    

    def applyQml(self, vlayer):
        pluginPath = os.path.split(os.path.dirname(__file__))[0]
        qmlPath = os.path.join(pluginPath, self.qmlPathFile)

        if os.path.exists(qmlPath):
            vlayer.loadNamedStyle(qmlPath)
            vlayer.triggerRepaint()
            self.map.addMapLayers([vlayer], False)
            layerTree = self.iface.layerTreeCanvasBridge().rootGroup()
            layerTree.insertChildNode(0, QgsLayerTreeLayer(vlayer)) 


    def show(self):
        paramsConnexion = self.db.getConnector()

        uri = QgsDataSourceUri()

        uri.setConnection(
            paramsConnexion["host"], 
            str(paramsConnexion["port"]), 
            paramsConnexion["dbname"], 
            paramsConnexion["user"], 
            paramsConnexion["password"]
        )

        uri.setDataSource("public", self.table, "geom", "1=1")
        uri.setKeyColumn('id')

        vlayer = self.getLayerLocation()

        if vlayer is None:
            vlayer = QgsVectorLayer(uri.uri(), self.table, "postgres")
            vlayer.setName(self.nameLayer)

            if vlayer.isValid():
                self.applyQml(vlayer)
        
        else:
            # vlayer.triggerRepaint() reloadAllLayers
            self.map.removeMapLayer(vlayer.id())
            self.map.reloadAllLayers()
            


       