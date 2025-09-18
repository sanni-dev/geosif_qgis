 # -*- coding: utf-8 -*-

import qgis

from qgis.core import Qgis as QGis
from qgis.core import *
from qgis.gui import *

from project.utils.maptools import Maptools
from project.utils.util import Util
from .data import DataCreationPoint
from project.edition.fiche.edit_fiche import EditFiche


class CreationPoint: 

    def __init__(self,parent):
        self.dlg=None
        self.parent=parent;                
        self.layerPoint=None
        
        self.util = Util()
        self.maptools = Maptools()
        self.oDataCreationPoint = DataCreationPoint()

    def initiliaze(self):
        self.loadComboTableFonctionnelle()

    def getParent(self):
        return self.parent
    
    def getComboTableFonctionnelle(self):
        return self.getOutilsDockwidget().cmb_table_fonctionnelle_point
    
    def loadComboTableFonctionnelle(self):
        self.loadCombo(
            self.getComboTableFonctionnelle(),
            self.getDataComboTableFonctionnelle()
        )
    
    def loadCombo(self, cmb, lstData):
        cmb.clear()
        cmb.addItem('', '')

        for dctData in lstData:
            cmb.addItem(dctData['label'], dctData['id'])
        
        cmb.setCurrentIndex(0)
    
    def getDataComboTableFonctionnelle(self):
        return self.oDataCreationPoint.getListTableFonctionnelle()
     
    def getLayerFromTable(self, table):
        oMaptools = Maptools()
        return oMaptools.getLayerFromTable(table)

    def getTableFromLayer(self, layer):
        oMaptools = Maptools()
        return oMaptools.getTableFromLayer(layer)
    
    def getOutilsDockwidget(self):
        return self.getParent().getOutilsDockwidget()
    
    def setSignal(self):   
        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.btn_mActionZoomToSelected_point.clicked.connect(self.btn_mActionZoomToSelected_click)
        outilsDockwidget.cmb_lot_point.currentIndexChanged['QString'].connect(self.on_cmb_lot_point_changed)

        outilsDockwidget.btn_mActionCapturePolygon_point.clicked.connect(self.ActionCapturePolygon)
        outilsDockwidget.btn_mActionVertexToolActiveLayer_point.clicked.connect(self.ActionVertexToolActiveLayer)
        outilsDockwidget.btn_mActionSelectRectangle_point.clicked.connect(self.ActionSelectRectangle)
        outilsDockwidget.btn_mActionMultiEdit_point.clicked.connect(self.ActionMultiEdit)
        outilsDockwidget.btn_mActionDeselectAll_point.clicked.connect(self.ActionDeselectAll)
        outilsDockwidget.btn_mActionDeleteSelectedFeatures_point.clicked.connect(self.ActionDeleteSelectedFeatures)

        self.getComboTableFonctionnelle().currentIndexChanged['QString'].connect(self.onComboTableFonctionnelleChanged)
        self.getComboParcelle().currentIndexChanged['QString'].connect(self.onComboParcelleChanged)
    
    def getValueCombo(self, cmb):
        return self.util.getValueCmb(cmb)
    
    def onComboTableFonctionnelleChanged(self):
        self.setActiveLayer()
        self.setToolTipAddButton()

        self.onComboParcelleChanged()
    
    def getTableByValueComboTableFonctionnelle(self, value):
        if not value:
            return False
        
        return value.split('::')[0]

    def getTableFonctionnelle(self):
        value = self.getValueCombo(self.getComboTableFonctionnelle())
        return self.getTableByValueComboTableFonctionnelle(value) 

    def setActiveLayer(self):
        table = self.getTableFonctionnelle()
        layer = self.getLayerFromTable(table) if table else None
        if not layer:
            self.layerPoint = None
            return
        
        self.layerPoint = layer
        qgis.utils.iface.setActiveLayer(self.layerPoint)
    
    def btn_mActionZoomToSelected_click(self):
        if not self.isLayerPoint():
            return
        
        self.setActiveLayer()
        qgis.utils.iface.setActiveLayer(self.layerPoint)
        mCanvas = qgis.utils.iface.mapCanvas()
        mCanvas.zoomToSelected()
        
    def ActionCapturePolygon(self):
        if not self.isLayerPoint() or not self.verifyIdParcelle():
            return
        
        self.setActiveLayer()
        self.setPointEditable()
        qgis.utils.iface.actionAddFeature().trigger()
        
    def ActionVertexToolActiveLayer(self):
        if not self.isLayerPoint():
            return
        
        self.setActiveLayer()
        self.setPointEditable()
        qgis.utils.iface.actionVertexTool().trigger()

    def ActionSelectRectangle(self):
        if not self.isLayerPoint():
            return
        
        self.setActiveLayer()
        self.setPointEditable()
        qgis.utils.iface.actionSelectRectangle().trigger()

    def ActionMultiEdit(self):
        if not self.isLayerPoint():
            return
        
        selected_features = self.layerPoint.selectedFeatures()
        if len(selected_features)!=1:
            qgis.utils.iface.messageBar().pushMessage(u"Un seul point doit etre sélectionné",  level=QGis.Critical,duration=5)               
            return

        id_obj = selected_features[0].attribute("id")
        table_obj = self.getTableFromLayer(self.layerPoint)
        EditFiche().openFicheEdit(id_obj, table_obj)

        # self.setPointEditable()
        # self.setActiveLayer()
        # self.getMenuSubMenu(u"Éditer",u"Modifier les attributs des entités sélectionnées").trigger()

    def ActionDeselectAll(self):
        if not self.isLayerPoint():
            return
        
        self.setActiveLayer()
        self.setPointEditable()
        self.layerPoint.removeSelection()

    def ActionDeleteSelectedFeatures(self):
        if not self.isLayerPoint():
            return
        
        self.setActiveLayer()
        self.setPointEditable()
        qgis.utils.iface.actionDeleteSelected().trigger()
    
    def setPointEditable(self):
        for table in self.getListTableFromComboTableFonctionnelle():
            layer = self.getLayerFromTable(table)
            if not layer:
                continue

            layer.startEditing()
            
    def on_cmb_lot_point_changed(self):
        self.loadComboParcelle() 

        outilsDockwidget = self.getOutilsDockwidget()
        outilsDockwidget.cmb_lot.setCurrentIndex(outilsDockwidget.cmb_lot_point.currentIndex())  

    def getDataComboParcelle(self):
        return self.oDataCreationPoint.getListParcelleByLot(self.getIdLot()) 
    
    def loadComboParcelle(self):
        self.loadCombo(
            self.getComboParcelle(),
            self.getDataComboParcelle()
        ) 
    
    def getIdParcelle(self):
        return self.getValueCombo(self.getComboParcelle())
    
    def onComboParcelleChanged(self):
        self.setActiveLayer()
        self.setLayerIdParcelleDefaultValueDefinition()

        if not self.verifyIdParcelle():
            iface = qgis.utils.iface
            if iface.actionAddFeature().isChecked():
                iface.actionPan().trigger()
            
        self.zoomParcelle()

    def setLayerIdParcelleDefaultValueDefinition(self):
        if not self.isLayerPoint():
            return

        indexFieldIdParcelle = self.layerPoint.fields().indexFromName('id_parcelle')
        self.layerPoint.setDefaultValueDefinition(indexFieldIdParcelle, QgsDefaultValue("'{}'".format(self.getIdParcelle())))  

    def isLayerPoint(self):
        return self.layerPoint is not None
    
    def getComboParcelle(self):
        return self.getOutilsDockwidget().cmb_parcelle_point

    def getIdLot(self):
        return self.getValueCombo(self.getComboLot())
    
    def getComboLot(self):
        return self.getOutilsDockwidget().cmb_lot_point

    def getListTableFromComboTableFonctionnelle(self):
        cmb = self.getComboTableFonctionnelle()
        lstValues = [cmb.itemData(i) for i in range(cmb.count()) if cmb.itemData(i)]
        lstValues = [value.split('::')[0] for value in lstValues]
        return lstValues
    
    def getMenuSubMenu(self, menuname, submenuname):
        return self.util.getMenuSubMenu(menuname, submenuname) 

    def isIdParcelleRequired(self):
        cmb = self.getComboTableFonctionnelle()
        value = self.getValueCombo(cmb)
        if not value:
            return False

        lstValues = value.split('::') 
        return lstValues[1].split('_')[1] == 'true'
    
    def verifyIdParcelle(self):
        if not self.isIdParcelleRequired():
            return True
        
        return bool(self.getIdParcelle())
    
    def commitChanges(self):
        for table in self.getListTableFromComboTableFonctionnelle():
            layer = self.getLayerFromTable(table)
            if not layer:
                continue

            layer.commitChanges()

    def rollBackChanges(self):
        for table in self.getListTableFromComboTableFonctionnelle():
            layer = self.getLayerFromTable(table)
            if not layer:
                continue

            layer.rollBack()
        
    def zoomParcelle(self):
        layerParcelle = self.getLayerFromTable('parcelle')
        if not layerParcelle:
            return
        
        request = QgsFeatureRequest(QgsExpression("id='{}'".format(self.getIdParcelle()))).setFlags(QgsFeatureRequest.NoGeometry).setSubsetOfAttributes([])
        selection = layerParcelle.getFeatures(request)
        ids = [i.id() for i in selection]
        layerParcelle.selectByIds( ids )
        mCanvas = qgis.utils.iface.mapCanvas()
        mCanvas.zoomToSelected()
        layerParcelle.removeSelection()
    
    def removeLayerFilter(self):
        cmb = self.getComboTableFonctionnelle()

        for index in range(cmb.count()):
            data = cmb.itemData(index)
            if not data:
                continue
            
            lstData = data.split('::')
            if not (isinstance(lstData, list) and len(lstData) == 2):
                continue

            layer = self.maptools.getLayerFromTable(lstData[0])
            if not layer:
                continue

            self.maptools.removeFilter(layer)
        
    def setToolTipAddButton(self):
        outilsDockwidget = self.getOutilsDockwidget()
        
        table = self.getTableFonctionnelle()
        sToolTip = ""
        if table:
            sToolTip = "Ajouter {}".format(table)

        outilsDockwidget.btn_mActionCapturePolygon_point.setToolTip(sToolTip)