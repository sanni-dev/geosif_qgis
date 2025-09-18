 # -*- coding: utf-8 -*-

import qgis

from qgis.core import Qgis as QGis

from qgis.core import *
from qgis.gui import *

from project.utils.maptools import Maptools
from .data import DataCreationParcelle
from project.utils.util import Util


class CreationParcelle: 

    def __init__(self,parent):
        self.dlg=None
        self.parent=parent;                
        self.firstLoad=True
        self.lstParcelle=[]
        self.layerParcelle=None
        self.noZoom=False
        
        self.dctIdFeatureMatchLot = {}

        self.oDataCreationParcelle = DataCreationParcelle()
        self.util = Util()
        self.maptools = Maptools()

    def initiliaze(self):
        self.initLayer()

    def getParent(self):
        return self.parent
    
    def getOutilsDockwidget(self):
        return self.getParent().getOutilsDockwidget()
    
    def getDataComboParcelle(self, idLot):
        return self.oDataCreationParcelle.getListParcelle(idLot)
    
    def getLayerFromTable(self, table):
        oMaptools = Maptools()
        return oMaptools.getLayerFromTable(table)

    def getValueCombo(self, cmb):
        return self.util.getValueCmb(cmb)
    
    def getLayerParcelle(self):
        return self.getLayerFromTable('parcelle')
    
    def setSignal(self):
        outilsDockwidget = self.getOutilsDockwidget()  
        outilsDockwidget.btn_mActionZoomToSelected_parcelle.clicked.connect(self.btn_mActionZoomToSelected_click)                          
        outilsDockwidget.cmb_lot_parcelle.currentIndexChanged.connect(self.on_cmb_lot_parcelle_changed)
        
        outilsDockwidget.cmb_parcelle.currentIndexChanged.connect(self.on_cmb_parcelle_changed)
        outilsDockwidget.btn_mActionCapturePolygon_parcelle.clicked.connect(self.ActionCapturePolygon)
        outilsDockwidget.btn_mActionVertexToolActiveLayer_parcelle.clicked.connect(self.ActionVertexToolActiveLayer)
        outilsDockwidget.btn_mActionSelectRectangle_parcelle.clicked.connect(self.ActionSelectRectangle)
        outilsDockwidget.btn_mActionMultiEdit_parcelle.clicked.connect(self.ActionMultiEdit)
        outilsDockwidget.btn_mActionDeselectAll_parcelle.clicked.connect(self.ActionDeselectAll)
        outilsDockwidget.btn_mActionDeleteSelectedFeatures_parcelle.clicked.connect(self.ActionDeleteSelectedFeatures)
            
        
    def initLayer(self):  
        layerParcelle = self.getLayerParcelle()   
        if not layerParcelle:
            return
        
        self.layerParcelle = layerParcelle    
        self.layerParcelle.featureAdded.connect( self.featureAdded )
        self.layerParcelle.selectionChanged.connect( self.selectionChanged )
    
    def isLayerParcelle(self):
        return self.layerParcelle is not None
    
    def ActionCapturePolygon(self):
        self.setParcelleEditable()
        qgis.utils.iface.actionAddFeature().trigger()
        
    def ActionVertexToolActiveLayer(self):
        self.setParcelleEditable()
        qgis.utils.iface.actionVertexTool().trigger()

    def ActionSelectRectangle(self):
        self.setParcelleEditable()
        qgis.utils.iface.actionSelectRectangle().trigger()

    def getIdParcelle(self):
        outilsDockwidget = self.getOutilsDockwidget()
        return self.getValueCombo(outilsDockwidget.cmb_parcelle)
    
    def ActionMultiEdit(self):
        from project.edition.fiche.edit_fiche import EditFiche
        
        EditFiche().openFicheEdit(self.getIdParcelle(), "public.parcelle")
        
        """
            selected_features = self.layerParcelle.selectedFeatures()
            if len(selected_features)!=1:
                self.geosif.iface.messageBar().pushMessage(u"Un seul parcelle doit etre sélectionné",  level=QGis.Critical,duration=5)               
                return
            self.setParcelleEditable()
            self.getMenuSubMenu(u"Éditer",u"Modifier les attributs des entités sélectionnées").trigger()
        """

    def ActionDeselectAll(self):
        self.setParcelleEditable()
        self.layerParcelle.removeSelection()

    def ActionDeleteSelectedFeatures(self):
        self.setParcelleEditable()
        qgis.utils.iface.actionDeleteSelected().trigger()
        self.on_cmb_lot_parcelle_changed()
    
    def setParcelleEditable(self):
        if not self.isLayerParcelle():
            return
        
        qgis.utils.iface.setActiveLayer(self.layerParcelle)
        self.layerParcelle.startEditing()

    def selectionChanged(self,features):
        outilsDockwidget = self.getOutilsDockwidget()
        self.noZoom=True
        if len(features)!=1:
           outilsDockwidget.cmb_parcelle.setCurrentIndex(0)
        else:
            index=1
            selected_features = self.layerParcelle.selectedFeatures()
            for feat in selected_features:
                
                for item in self.lstParcelle:
                    if item['id']==feat['id']:
                        outilsDockwidget.cmb_parcelle.setCurrentIndex(index)
                        
                        return
                    else:
                        index=index+1
            
        self.noZoom=False     
            
    def featureAdded(self, id):                   
        self.on_cmb_lot_parcelle_changed()

        self.dctIdFeatureMatchLot[str(id)] = self.getIdLot()

    def getIdLot(self):
        return self.util.getValueCmb(self.getOutilsDockwidget().cmb_lot_parcelle)
        
    def on_cmb_parcelle_changed(self):
        if not self.isLayerParcelle():
            return
        
        outilsDockwidget = self.getOutilsDockwidget()
        
        qgis.utils.iface.setActiveLayer(self.layerParcelle)
        
        if outilsDockwidget.cmb_parcelle.currentText()=='':
            self.layerParcelle.removeSelection()
        else:
            if self.noZoom==False:
                self.btn_mActionZoomToSelected_click()
            
    def btn_mActionZoomToSelected_click(self):
        outilsDockwidget = self.getOutilsDockwidget()
        qgis.utils.iface.setActiveLayer(self.layerParcelle)
        request = QgsFeatureRequest(QgsExpression("id='{}'".format(self.getValueCombo(outilsDockwidget.cmb_parcelle)))).setFlags(QgsFeatureRequest.NoGeometry).setSubsetOfAttributes([])
        selection = self.layerParcelle.getFeatures(request)
        ids = [i.id() for i in selection]
        self.layerParcelle.selectByIds( ids )
        mCanvas = qgis.utils.iface.mapCanvas()
        mCanvas.zoomToSelected()

    def on_cmb_lot_parcelle_changed(self):
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.cmb_lot.setCurrentIndex(outilsDockwidget.cmb_lot_parcelle.currentIndex())  
        
        outilsDockwidget.cmb_parcelle.clear()
        outilsDockwidget.cmb_parcelle.addItem("", "")

        idLot = self.getValueCombo(outilsDockwidget.cmb_lot_parcelle)
        bEnableButtonsEditParcelle = True if idLot else False
        self.enableButtonsEditParcelle(bEnableButtonsEditParcelle)

        if len(self.getParent().oCreationLot.lstLot)==0:
            return
            
        if outilsDockwidget.cmb_lot_parcelle.currentIndex()<1:
            return
            
        if outilsDockwidget.cmb_lot_parcelle.currentIndex()>0:
            self.lstParcelle = self.getDataComboParcelle(idLot)   
            for item in self.lstParcelle:
                try: 
                    outilsDockwidget.cmb_parcelle.addItem(item['label'], item['id'])                
                except ValueError:
                    err=1
    
    def getMenuSubMenu(self, menuname, submenuname):
        return self.util.getMenuSubMenu(menuname, submenuname) 

    def rollBackChanges(self):
        self.setLayer()
        
        self.layerParcelle.rollBack()

        self.dctIdFeatureMatchLot = {}

    def commitChanges(self):
        self.setLayer()

        dctParcelleLinkLot = {}

        for feat in self.layerParcelle.getFeatures(self.getListIdAddedFeatures()):
            dctParcelleLinkLot[feat['id']] = self.dctIdFeatureMatchLot[str(feat.id())]

        list_parcelles_with_changed_geometries = self.getListChangedGeometriesFeatures()

        self.layerParcelle.commitChanges()

        for feat in self.layerParcelle.getFeatures(list_parcelles_with_changed_geometries):
            id_parcelle = feat.attributes()[0]
            self.oDataCreationParcelle.updateParcelleSuperficieOnChange(id_parcelle)

        self.dctIdFeatureMatchLot = {}

        self.linkParcelleToLot(dctParcelleLinkLot)

    def getListIdAddedFeatures(self):
        oEditBuffer = self.layerParcelle.editBuffer()
        return list(oEditBuffer.addedFeatures()) if oEditBuffer else []
    
    def getListChangedGeometriesFeatures(self):
        oEditBuffer = self.layerParcelle.editBuffer()
        return list(oEditBuffer.changedGeometries()) if oEditBuffer else []

    def linkParcelleToLot(self, dctData):
        self.oDataCreationParcelle.linkParcelleToLot(dctData)
    
    def enableButtonsEditParcelle(self, bEnable):
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.btn_mActionCapturePolygon_parcelle.setEnabled(bEnable)
    
    def setLayer(self):
        layerParcelle = self.getLayerParcelle()   
        if not layerParcelle:
            return
        
        self.layerParcelle = layerParcelle  
    
    def removeLayerFilter(self):
        layer = self.getLayerParcelle()
        if not layer:
            return
        
        self.maptools.removeFilter(layer)