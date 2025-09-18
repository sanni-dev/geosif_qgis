 # -*- coding: utf-8 -*-

import qgis

from PyQt5.QtWidgets import (
    QFileDialog,
    QMessageBox
) 

from qgis.core import Qgis as QGis
from qgis.core import *
from qgis.gui import *
from qgis.utils import iface

from project.utils.util import Util
from project.utils.maptools import Maptools
from project.utils.id_lot import IdLot
from .data import DataCreationLot
from config import Config


class CreationLot: 
    
    def __init__(self,parent):
        self.dlg=None
        self.parent=parent;                
        self.firstLoad=True
        self.lstBureau=[]
        self.lstLot=[]
        self.layerLot=None
        self.noZoom=False

        self.dctIdFeatureInBureau = {}

        self.oDataCreationLot = DataCreationLot()
        self.config = Config()
        self.util = Util()
        self.maptools = Maptools()

        self.initCrsDest()
    
    def initCrsDest(self):
        self.crsDest = self.config.getCrs()

    def initiliaze(self):
        self.initLayer()
        self.loadComboBureau()

        outilsDockwidget = self.getOutilsDockwidget()
        idBureau = self.getValueCombo(outilsDockwidget.cmb_bureau_lot)
        self.lstLot=self.getDataComboLot(idBureau)

    def getParent(self):
        return self.parent
    
    def isAtelier(self):
        return self.config.isAtelier()
    
    def isBureau(self):
        return self.config.isBureau()
    
    def getValueCombo(self, cmb):
        return self.util.getValueCmb(cmb)
    
    def getDataComboBureau(self):
        return self.oDataCreationLot.getListBureau()
    
    def getDataComboLot(self, idBureau):
        return self.oDataCreationLot.getListLot(idBureau)
    
    def getOutilsDockwidget(self):
        return self.getParent().getOutilsDockwidget()
    
    def getLayerFromTable(self, table):
        return self.maptools.getLayerFromTable(table)
    
    def openLot(self, id_lot):
        if not id_lot:
            return
        
        iface.vectorLayerTools().stopEditing(self.layerLot, False)
        self.maptools.openLot(id_lot)
        iface.vectorLayerTools().startEditing(self.layerLot)

    def getLayerLot(self):
        return self.getLayerFromTable('lot')
        
    def setSignal(self):   
        outilsDockwidget = self.getOutilsDockwidget()   
        outilsDockwidget.btn_mActionZoomToSelected.clicked.connect(self.btn_mActionZoomToSelected_click)
        outilsDockwidget.btn_mActionZoomToSelected_bureau.clicked.connect(self.btn_mActionZoomToSelected_bureau_click)
        outilsDockwidget.btn_importlot.clicked.connect(self.btn_importlot_click)
        outilsDockwidget.cmb_bureau_lot.currentIndexChanged['QString'].connect(self.on_cmb_bureau_lot_changed)
        
        outilsDockwidget.cmb_lot.currentIndexChanged['QString'].connect(self.on_cmb_lot_changed)
        
        
        outilsDockwidget.btn_mActionCapturePolygon.clicked.connect(self.ActionCapturePolygon)
        outilsDockwidget.btn_mActionVertexToolActiveLayer.clicked.connect(self.ActionVertexToolActiveLayer)
        
        outilsDockwidget.btn_mActionSelectRectangle.clicked.connect(self.ActionSelectRectangle)
        outilsDockwidget.btn_mActionMultiEdit.clicked.connect(self.ActionMultiEdit)
        outilsDockwidget.btn_mActionDeselectAll.clicked.connect(self.ActionDeselectAll)
        outilsDockwidget.btn_mActionDeleteSelectedFeatures.clicked.connect(self.ActionDeleteSelectedFeatures)
    
    def getComboBureau(self):
        return self.getOutilsDockwidget().cmb_bureau_lot
    
    def isLayerLot(self):
        return self.layerLot is not None
    
    def initLayer(self):
        layerLot = self.getLayerLot()
        if not layerLot:
            return
        
        self.layerLot = layerLot
        self.layerLot.featureAdded.connect( self.featureAdded )
        self.layerLot.selectionChanged.connect( self.selectionChanged )
        self.layerLot.afterCommitChanges.connect( self.afterCommitChanges )
    
    def loadComboBureau(self):
        cmbBureau = self.getComboBureau()
        cmbBureau.clear()

        # if not self.isAtelier():
        #     return
        
        self.lstBureau = self.getDataComboBureau()

        cmbBureau.addItem('', '')
        for item in self.lstBureau:
            cmbBureau.addItem(item['label'], item['id'])

        if self.isBureau() and self.lstBureau:
            cmbBureau.setCurrentIndex(1)

    def ActionCapturePolygon(self):
        oIdLot = IdLot()
        if not oIdLot.isValidSeqIdLot():
            return
        
        self.setLotEditable()
        qgis.utils.iface.actionAddFeature().trigger()
        
    def ActionVertexToolActiveLayer(self):
        self.setLotEditable()
        qgis.utils.iface.actionVertexTool().trigger()

    def ActionSelectRectangle(self):
        self.setLotEditable()
        qgis.utils.iface.actionSelectRectangle().trigger()

    def ActionMultiEdit(self):
        selected_features = self.layerLot.selectedFeatures()
        if len(selected_features)!=1:
            qgis.utils.iface.messageBar().pushMessage(u"Un seul lot doit etre sélectionné",  level=QGis.Critical,duration=5)               
            return
        self.setLotEditable()
        self.getMenuSubMenu(u"Éditer",u"Modifier les attributs des entités sélectionnées").trigger()

    def ActionDeselectAll(self):
        self.setLotEditable()
        layerLot = self.getLayerLot()
        if layerLot:
            layerLot.removeSelection()

    def ActionDeleteSelectedFeatures(self):
        self.setLotEditable()
        qgis.utils.iface.actionDeleteSelected().trigger()
        self.on_cmb_bureau_lot_changed()
    
    def btn_mActionZoomToSelected_click(self):
        if not self.isLayerLot():
            return
        
        outilsDockwidget = self.getOutilsDockwidget()
        id_lot = self.getValueCombo(outilsDockwidget.cmb_lot)

        self.openLot(id_lot)

        qgis.utils.iface.setActiveLayer(self.layerLot)            
        request = QgsFeatureRequest(QgsExpression("id='{}'".format(id_lot))).setFlags(QgsFeatureRequest.NoGeometry).setSubsetOfAttributes([])
        selection = self.layerLot.getFeatures(request)
        ids = [i.id() for i in selection]
            
        if len(ids)>0:
            self.layerLot.selectByIds( ids )            

    def btn_mActionZoomToSelected_bureau_click(self):
        if not self.isLayerLot():
            return
        
        outilsDockwidget = self.getOutilsDockwidget()

        layerLot = self.getLayerLot()
        layerLot.selectByExpression("id LIKE '{}%'".format(self.getValueCombo(outilsDockwidget.cmb_bureau_lot)))

        mCanvas = qgis.utils.iface.mapCanvas()
        qgis.utils.iface.setActiveLayer(layerLot)
        mCanvas.zoomToSelected()
        layerLot.removeSelection()

    def btn_importlot_click(self):
        idBureau = self.getIdBureau()
        if not idBureau:
            return
        
        outilsDockwidget = self.getOutilsDockwidget()
        buttonReply = QMessageBox.question(outilsDockwidget, 'PyQt5 message', "Voulez vous importer dans le bureau '" + outilsDockwidget.cmb_bureau_lot.currentText() + "' ?", QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if buttonReply == QMessageBox.Yes:
            
            self.setLotEditable()
        
            filter =  "ESRI Shape File (*.shp);" 
            filename, selected_filter = QFileDialog.getOpenFileName(outilsDockwidget,'Importer des lots',"",filter)
            if filename:
            
                vlayer = QgsVectorLayer(filename, "Import lots", "ogr")
                crs = vlayer.crs()
                crsSrc = crs
                # crsDest = QgsCoordinateReferenceSystem("EPSG:32735")  
                # transformContext = QgsProject.instance().transformContext()
                #xform = QgsCoordinateTransform(crsSrc, crsDest, QgsProject.instance())

                crsSrc = QgsCoordinateReferenceSystem(crs)    # UTM 22 Nord
                crsDest = QgsCoordinateReferenceSystem(self.crsDest)   
                # context = QgsCoordinateTransformContext()
                # xform = QgsCoordinateTransform(crsSrc, crsDest, context)
                
                iface = qgis.utils.iface
                #QgsProject.instance().addMapLayer(vlayer)
                fields = self.layerLot.fields()
                featureList = []
                if not vlayer.isValid():
                    iface.messageBar().pushMessage(u"Le shapefile n'est pas valide",  level=QGis.Critical,duration=5)   
                    return;            
                else:
                    fieldName=''
                    featuresLots = self.layerLot.getFeatures("id LIKE '{}%'".format(self.getValueCombo(outilsDockwidget.cmb_bureau_lot)))
                    lstNom=[]
                    for feat in featuresLots:
                        lstNom.append(feat['nom'])
                
                    features = vlayer.getFeatures()
                    for feat in features:
                        attrs = feat.attributes()                
                        idx= vlayer.fields().indexFromName('nom')
                        if idx>-1:
                            fieldName='nom'
                        
                        else:
                            idx= vlayer.fields().indexFromName('Nom')
                            if idx>-1:
                                fieldName='Nom'
                            
                            else:
                                iface.messageBar().pushMessage(u"L'attribut 'nom' n'existe pas dans le shapefile",  level=QGis.Critical,duration=5)
                                return
                        break
                    
                            
                    features = vlayer.getFeatures()
                    for feat in features:
                        if feat[fieldName] in lstNom :                
                            iface.messageBar().pushMessage(u"Import impossible, les noms doivent etre unique",  level=QGis.Critical,duration=5)
                            return                    
                        else:
                            lstNom.append(feat[fieldName])
                    
                
                    features = vlayer.getFeatures()
                    for feat in features:           
                    
                        feature = QgsFeature()
                        # inform the feature of its fields
                        feature.setFields(fields)

                        feature.setGeometry(self.reprojectGeometry(feat.geometry(),crsSrc,crsDest))
                        feature['nom'] = feat[fieldName]  
                    
                        featureList.append(feature)                    

                    self.layerLot.addFeatures(featureList)
                    
                    self.commitChanges()

                    QgsProject.instance().reloadAllLayers()
                    iface.messageBar().pushMessage(u"Lot importés",  level=QGis.Success,duration=5) 
    
    def reprojectGeometry(self, geom,crsSrc,crsDest):
        # Defining the crs from src and destiny
        iface = qgis.utils.iface
        canvas = iface.mapCanvas()
        
        # Creating a transformer
        coordinateTransformer = QgsCoordinateTransform(crsSrc, crsDest, QgsProject.instance())
        geomType =  geom.type()
        print(geomType)
        # Transforming the points
        if geomType == QgsWkbTypes.LineGeometry:
            geomList = geom.asPolyline()
        elif geomType == QgsWkbTypes.PolygonGeometry:
            print(geom.isMultipart())
            if geom.isMultipart()==True:
                for poly in geom.asMultiPolygon():
                    geomList = poly
                    break
                
        else:
            geomList = geom.asPolygon()
        newGeom = []
        for j in range(len(geomList)):
            if geomType == QgsWkbTypes.LineGeometry:
                newGeom.append(coordinateTransformer.transform(geomList[j]))
            elif geomType == QgsWkbTypes.PolygonGeometry:
                line = geomList[j]
                for i in range(len(line)):
                    point = line[i]
                    newGeom.append(coordinateTransformer.transform(point))
        if geomType == QgsWkbTypes.LineGeometry:
            return QgsGeometry.fromPolylineXY(newGeom)
        elif geomType == QgsWkbTypes.PolygonGeometry:
            return QgsGeometry.fromPolygonXY([newGeom])
        return geom 


    def setLotEditable(self):
        if not self.isLayerLot():
            return
        
        qgis.utils.iface.setActiveLayer(self.layerLot)
        self.layerLot.startEditing()

    def selectionChanged(self,features):
        outilsDockwidget = self.getOutilsDockwidget()
        self.noZoom=True

        if len(features)!=1:
            outilsDockwidget.cmb_lot.setCurrentIndex(0)
        else:
            index=1
            selected_features = self.layerLot.selectedFeatures()
            for feat in selected_features:
                
                for item in self.lstLot:
                    if item['id']==feat['id']:
                        outilsDockwidget.cmb_lot.setCurrentIndex(index)
                        outilsDockwidget.cmb_lot_point.setCurrentIndex(index)
                        outilsDockwidget.cmb_lot_parcelle.setCurrentIndex(index)                        
                        break
                    else:
                        index=index+1
        self.noZoom=False

        qgis.utils.iface.setActiveLayer(self.layerLot)       

    def addIdFeatureInBureau(self, idFeature):
        idBureau = self.getIdBureau()
        if idBureau not in self.dctIdFeatureInBureau:
            self.dctIdFeatureInBureau[str(idBureau)] = [idFeature]
        else:
            self.dctIdFeatureInBureau[str(idBureau)].append(idFeature)

    def featureAdded(self, id):
        self.addIdFeatureInBureau(id)

        self.on_cmb_bureau_lot_changed()
    
    def afterCommitChanges(self):       
        self.dctIdFeatureInBureau = {}

        self.on_cmb_bureau_lot_changed()

    def on_cmb_lot_changed(self):
        if not self.isLayerLot():
            return
        
        outilsDockwidget = self.getOutilsDockwidget()
        self.layerLot=self.getLayerLot()
        if outilsDockwidget.cmb_lot.currentText()=='':
            self.layerLot.removeSelection()
    
        if self.noZoom==False:
            self.btn_mActionZoomToSelected_click()
    
    def on_cmb_bureau_lot_changed(self, showEdition=True):
        outilsDockwidget = self.getOutilsDockwidget()
        if showEdition :
            outilsDockwidget.qw_edition.show()
        else :
            outilsDockwidget.qw_edition.hide()

        idBureau = self.getValueCombo(outilsDockwidget.cmb_bureau_lot)
        self.lstLot=self.getDataComboLot(idBureau)
        if (self.isBureau() and len(self.lstLot)==0):
            outilsDockwidget.qw_edition.hide()
        else:
            outilsDockwidget.qw_edition.show()

        outilsDockwidget.qw_edition.show()

        outilsDockwidget.cmb_lot_parcelle.clear()
        outilsDockwidget.cmb_lot.clear()
        outilsDockwidget.cmb_lot_point.clear()
        
        outilsDockwidget.cmb_lot.addItem("", "")
        outilsDockwidget.cmb_lot_point.addItem("", "")
        outilsDockwidget.cmb_lot_parcelle.addItem("", "")
        
        for item in self.lstLot:
            try: 
                outilsDockwidget.cmb_lot_parcelle.addItem(item['label'], item['id'])
                outilsDockwidget.cmb_lot_point.addItem(item['label'], item['id'])
                
                outilsDockwidget.cmb_lot.addItem(item['label'], item['id'])

            except ValueError:
                err=1
    
        layer = self.getLayerLot()
        if layer:
            idx = layer.fields().indexFromName('nom')
            layer.setDefaultValueDefinition(idx, QgsDefaultValue(self.getDefaultNomLot()))
       
        self.btn_mActionZoomToSelected_bureau_click()

        bEnableButtonsEditLot = True if idBureau else False
        
        self.enableButtonsEditLot(bEnableButtonsEditLot)
    
    def getMenuSubMenu(self, menuname, submenuname):
        return self.util.getMenuSubMenu(menuname, submenuname)

    def commitChanges(self):
        self.setLayer()
        
        idFieldIndex = self.layerLot.fields().indexOf('id')

        for feat in self.layerLot.getFeatures(self.getListIdAddedFeatures()):
            idFeat = feat.id()

            idBureau = self.getIdBureauByIdFeature(idFeat)
            if not idBureau:
                continue

            newIdLot = self.getNewIdLot(idBureau)
            if not newIdLot:
                self.layerLot.deleteFeature(idFeat)
                continue
            
            self.layerLot.changeAttributeValue(idFeat, idFieldIndex, newIdLot)

        self.layerLot.commitChanges()
    
    def getIdBureauByIdFeature(self, idFeature):
        for idBureau, lstIdFeature in self.dctIdFeatureInBureau.items():
            if idFeature in lstIdFeature:
                return idBureau
        
        return None

    def getCountFeaturesByIdBureau(self, idBureau):
        for id, lstIdFeature in self.dctIdFeatureInBureau.items():
            if id == str(idBureau):
                return len(lstIdFeature)
        
        return 0
    
    def getListIdAddedFeatures(self):
        oEditBuffer = self.layerLot.editBuffer()
        return list(oEditBuffer.addedFeatures()) if oEditBuffer else []
    
    def getIdBureau(self):
        return self.util.getValueCmb(self.getOutilsDockwidget().cmb_bureau_lot)

    def getBureauLabel(self):
        return self.getOutilsDockwidget().cmb_bureau_lot.currentText()
    
    def getNewIdLot(self, idBureau):
        return self.oDataCreationLot.getNewId(idBureau)
    
    def rollBackChanges(self):
        self.setLayer()

        self.layerLot.rollBack()

        self.dctIdFeatureInBureau = {}
    
    def getCountLot(self):
        return self.oDataCreationLot.getCountLotByIdBureau(self.getIdBureau())

    def getDefaultNomLot(self):
        nextNumLot = self.getCountLot() + self.getCountFeaturesByIdBureau(self.getIdBureau()) + 1
        return "'{}-lot{}{}'".format(
            self.getBureauLabel(),
            self.getPrefixeNumLot(),
            nextNumLot
        )
    
    def getPrefixeNumLot(self):
        return '' if self.isAtelier() else 'b'
    
    def enableButtonsEditLot(self, bEnable):
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.btn_mActionCapturePolygon.setEnabled(bEnable)
        outilsDockwidget.btn_importlot.setEnabled(bEnable)
    
    def setLayer(self):
        layerLot = self.getLayerLot()
        if not layerLot:
            return
        
        self.layerLot = layerLot
    
    def removeLayerFilter(self):
        self.maptools.removeFilterOnLot()