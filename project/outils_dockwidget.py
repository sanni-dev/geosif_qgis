# -*- coding: utf-8 -*-
"""
/***************************************************************************
 GeoSif
                                 A QGIS plugin
 Collecte de données parcellaire
                              -------------------
        begin                : 2023-02-27
        git sha              : $Format:%H$
        copyright            : (C) 2023 by GEOFIT
        email                : geosif@geofit.fr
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

from PyQt5 import uic, QtWidgets
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QMessageBox)

from project.utils.util import Util
from project.utils.db import Db
from config import Config

from project.bar_code.bar_code_dialog import BarCodeDialog
from project.bureau.create_lot.create_lot_dialog import CreateLotDialog
from project.edition.edition import Edition
from project.atelier.export_lot.export_lot_dialog import ExportLotDialog
from project.bureau.import_lot_at.import_lot_at_dialog import ImportLotATDialog
from project.bureau.import_lot_terrain.import_lot_terrain_dialog import ImportLotTerrainDialog
from project.edition.fiche.edit_fiche import EditFiche
from project.edition.liasse.edit_fiche import EditFicheLiasse
from project.edition.controle.ctrl_edit_form import EditFormControle
from project.envoie_terrain.envoie_terrain_dialog import EnvoieTerrainDialog
from project.utils.maptools import Maptools
from project.users.dataAccess.user_functionnality_access import UserAccess
from project.outils.outils_parcelle import OutilsParcelle
from project.controle.dlgcontrole import ControleDialog

from project.fiche.create_fiche_dialog import CreateFicheDialog

pluginPath = os.path.split(os.path.dirname(__file__))[0]
    
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, 'ui', 'outils_dockwidget.ui'))


class OutilsDockwidget(QtWidgets.QDockWidget, FORM_CLASS):

    closingPlugin = pyqtSignal()
    controleDialog = None
    
    def __init__(self, parent=None):
        """Constructor."""
        super(OutilsDockwidget, self).__init__(parent)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)

        self.util = Util()
        self.db = Db()
        self.config = Config()
        self.maptools = Maptools()
        self.UserAccess = UserAccess()

        self.oEdition = Edition(self)
        self.oEditFiche = EditFiche(self)
        self.oEditFicheLiasse = EditFicheLiasse(self)
        self.oEditFormControle = EditFormControle(self)
        self.oOutilsParcelle = OutilsParcelle(self)

        self.btn_open_cf.setIcon(self.createIcon("viewcf.png"))
        self.btn_build_cf.setIcon(self.createIcon("generate.png"))
        self.btn_open_sheet.setIcon(self.createIcon("sheet.png"))

        self.setIconButtons()
        self.setSignal()

        self.initUi()

    def createIcon(self, pathPng):
        iconViewCf = QIcon(os.path.join(
                os.path.dirname(__file__),
                '../icons',
                pathPng
            )
        )
        return iconViewCf

    def closeEvent(self, event):
        self.closingPlugin.emit()
        event.accept()
    
    def setSignal(self):
        self.btn_generate_codebarre.clicked.connect(self.onGenerateBarCode) 
        self.btn_create_lot.clicked.connect(self.onCreateLot)
        self.btn_AT_envoi.clicked.connect(self.onExportLotToBU) 
        self.btn_BU_reception.clicked.connect(self.onImportLotFromAT) 
        self.btn_BU_reception_terrain.clicked.connect(self.onImportLotFromTerrain)
        self.btn_open_lot.clicked.connect(self.onOpenLot)
        self.btn_envoi_terrain.clicked.connect(self.onSendingToGround)
        self.btn_AT_reception.clicked.connect(self.onImportLotFromBureau) 
        self.btn_BU_envoi.clicked.connect(self.onExportLotToAT)
        self.btn_zoom.clicked.connect(self.onZoomGlobale)
        self.btn_generate_fiche.clicked.connect(self.onCreateFiche)
        self.oEdition.setSignal()
        self.oEditFiche.setSignal()
        self.oEditFicheLiasse.setSignal()
        self.oEditFormControle.setSignal()
        self.oOutilsParcelle.setSignal()


        self.btn_parc_form.clicked.connect(lambda: self.runControleDialog("parc_form"))
        self.btn_form_parc.clicked.connect(lambda: self.runControleDialog("form_parc"))
        self.btn_identifiant.clicked.connect(lambda: self.runControleDialog("identifiant"))
        self.btn_parc_lot.clicked.connect(lambda: self.runControleDialog("parc_lot"))
        self.btn_parc_recouv.clicked.connect(lambda: self.runControleDialog("parc_recouv"))
        self.btn_err_geom.clicked.connect(lambda: self.runControleDialog("erreur_geom"))
        self.btn_liasse.clicked.connect(lambda: self.runControleDialog("erreur_liasse"))
        self.btn_superficie.clicked.connect(lambda: self.runControleDialog("superficie_elevee"))
        self.btn_ctrl_geom.clicked.connect(lambda: self.runControleDialog("controle_geom"))

    def runControleDialog(self, source=None):
        if not self.maptools.getLayerFromTable("parcelle"):
            QMessageBox.warning(self.outilsDockwidget, "Erreur", "Couche parcelle non trouvée !", QMessageBox.Ok)
            return

        if self.controleDialog == None:
            self.controleDialog = ControleDialog()

        self.controleDialog.showDialog(source)

    def onControlIdentifiant(self):
        from project.controle.dlg_identifiant import DlgIdentifiant
        oDlg = DlgIdentifiant()
        oDlg.showDialog()

    def onSendingToGround(self):
        oDlg = EnvoieTerrainDialog()
        oDlg.showDialog()

    def onGenerateBarCode(self):
        self.oBarCodeDialog = BarCodeDialog()
        self.oBarCodeDialog.show()

    def setIconButtons(self):
        self.util.setIconButton(self.btn_mActionZoomToSelected_bureau, 'mActionZoomToSelected.png') 
        self.util.setIconButton(self.btn_importlot, 'importLot.png') 
        self.util.setIconButton(self.btn_mActionCapturePolygon, 'mActionCapturePolygon.png') 
        self.util.setIconButton(self.btn_mActionVertexToolActiveLayer, 'mActionVertexToolActiveLayer.png') 
        self.util.setIconButton(self.btn_mActionZoomToSelected, 'mActionZoomToSelected.png') 
        self.util.setIconButton(self.btn_mActionSelectRectangle, 'mActionSelectRectangle.png') 
        self.util.setIconButton(self.btn_mActionMultiEdit, 'mActionMultiEdit.png') 
        self.util.setIconButton(self.btn_mActionDeselectAll, 'mActionDeselectAll.png') 
        self.util.setIconButton(self.btn_mActionDeleteSelectedFeatures, 'mActionDeleteSelectedFeatures.png') 
        self.util.setIconButton(self.btn_mActionCapturePolygon_parcelle, 'mActionCapturePolygon.png') 
        self.util.setIconButton(self.btn_mActionVertexToolActiveLayer_parcelle, 'mActionVertexToolActiveLayer.png') 
        self.util.setIconButton(self.btn_mActionZoomToSelected_parcelle, 'mActionZoomToSelected.png') 
        self.util.setIconButton(self.btn_mActionSelectRectangle_parcelle, 'mActionSelectRectangle.png') 
        self.util.setIconButton(self.btn_mActionMultiEdit_parcelle, 'mActionMultiEdit.png') 
        self.util.setIconButton(self.btn_mActionDeselectAll_parcelle, 'mActionDeselectAll.png') 
        self.util.setIconButton(self.btn_mActionDeleteSelectedFeatures_parcelle, 'mActionDeleteSelectedFeatures.png') 
        self.util.setIconButton(self.btn_mActionCapturePolygon_point, 'mActionCapturePoint.png') 
        self.util.setIconButton(self.btn_mActionVertexToolActiveLayer_point, 'mActionVertexToolActiveLayer.png') 
        self.util.setIconButton(self.btn_mActionZoomToSelected_point, 'mActionZoomToSelected.png') 
        self.util.setIconButton(self.btn_mActionSelectRectangle_point, 'mActionSelectRectangle.png') 
        self.util.setIconButton(self.btn_mActionMultiEdit_point, 'mActionMultiEdit.png') 
        self.util.setIconButton(self.btn_mActionDeselectAll_point, 'mActionDeselectAll.png') 
        self.util.setIconButton(self.btn_mActionDeleteSelectedFeatures_point, 'mActionDeleteSelectedFeatures.png') 
        self.util.setIconButton(self.btn_sheet_edit, 'mFormEdit.png')
        self.util.setIconButton(self.btn_bundle, 'bundle.png')

    def show(self):
        super().show()

        self.oEdition.initiliaze()
    
    def onExportLotToBU(self):
        self.oExportLotDialog = ExportLotDialog()
        self.oExportLotDialog.show()

    def onImportLotFromAT(self):
        self.oImportLotATDialog = ImportLotATDialog()
        self.oImportLotATDialog.show() 
    
    def onImportLotFromTerrain(self):
        self.oImportLotTerrainDialog = ImportLotTerrainDialog() 
        self.oImportLotTerrainDialog.show()
        
    def onCreateLot(self):
        CreateLotDialog().showDialog()

    def onCreateFiche(self):
        CreateFicheDialog().showDialog()

    def onOpenLot(self):
        from project.open_lot.open_dialog import openLotDialog
        oDlg = openLotDialog()
        oDlg.showDialog()
    
    def onImportLotFromBureau(self):
        self.oImportLotATDialog = ImportLotATDialog()
        self.oImportLotATDialog.show() 
    
    def onExportLotToAT(self):
        self.oExportLotDialog = ExportLotDialog()
        self.oExportLotDialog.show()

    def onZoomGlobale(self):
        self.maptools.showAllData()

    def getIface(self):
        return self.iface

    def setIface(self, iface):
        self.iface = iface

    def isAtelier(self):
        return self.config.isAtelier()
    
    def isBureau(self):
        return self.config.isBureau()
    
    def isAllowed(self, access):
        return self.UserAccess.isAllowed(access)
    
    def setBtnSuperficieText(self):
        superficie_elevee = self.config.getLimitSuperficie()
        if superficie_elevee['unite'] == "ha":
            superficie = str(superficie_elevee['superficie']) + " ha"
        else:
            superficie = str(superficie_elevee['superficie']) + " m2"

        self.btn_superficie.setText("Parcelles avec superficie supérieure à " + superficie)
    
    def initUi(self):
        # self.qw_edition.setVisible(self.isAtelier())
        # self.btn_lot.setVisible(self.isAtelier())
        self.l_AT_envoi.setVisible(self.isAtelier())
        self.btn_AT_envoi.setVisible(self.isAtelier())
        self.l_AT_reception.setVisible(self.isAtelier())
        self.btn_AT_reception.setVisible(self.isAtelier())
        self.l_BU_reception.setVisible(self.isBureau())
        self.btn_BU_reception.setVisible(self.isBureau())
        self.l_BU_envoi.setVisible(self.isBureau())
        self.btn_BU_envoi.setVisible(self.isBureau())
        self.l_BU_envoi_terrain.setVisible(self.isBureau())
        self.btn_envoi_terrain.setVisible(self.isBureau())
        self.l_BU_reception_terrain.setVisible(self.isBureau())
        self.btn_BU_reception_terrain.setVisible(self.isBureau())
        # self.btn_generate_codebarre.setVisible(self.isAtelier()) 
        # self.btn_err_geom.hide()
        # self.btn_parc_recouv.hide()
        # self.btn_parc_lot.hide()
        self.w_bureau.setVisible(self.isAtelier())

        self.btn_mActionMultiEdit_point.setVisible(False)

        # hide tool_parcelle_box
        self.tool_parcelle_box.setVisible(self.isAllowed("tool_parcelle_box"))
        self.btn_build_cf.setVisible(True)
        self.btn_open_sheet.setVisible(True)
        self.btn_open_cf.setVisible(True)

        self.setBtnSuperficieText()

        # verify if the user is allowed to the functionnality
        self.btn_open_lot.setVisible(self.isAllowed("ouvrir_lot"))
        self.btn_parc_form.setVisible(self.isAllowed("parcelles_sans_formulaires"))
        self.btn_form_parc.setVisible(self.isAllowed("formulaires_sans_parcelles"))
        self.btn_identifiant.setVisible(self.isAllowed("incoherence_identifiants"))
        self.btn_liasse.setVisible(self.isAllowed("parcelle_liasse_incomplete"))
        self.btn_parc_lot.setVisible(self.isAllowed("parcelle_sortant_lot"))
        self.btn_parc_recouv.setVisible(self.isAllowed("parcelle_recouvrement"))
        self.btn_err_geom.setVisible(self.isAllowed("anomalies_geometriques"))
        self.btn_superficie.setVisible(self.isAllowed("superficie_elevee"))
        
        self.l_validation_carto.setVisible(self.isAllowed("controle_geometrique"))
        self.btn_ctrl_geom.setVisible(self.isAllowed("controle_geometrique"))
        
        # regrouped to btn btn_ctrl_geom (delete from UI ?)
        self.btn_superficie.setVisible(False)
        self.btn_parc_lot.setVisible(False)
        self.btn_parc_recouv.setVisible(False)
        self.btn_err_geom.setVisible(False)
