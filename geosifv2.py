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
from qgis.PyQt.QtCore import QSettings, QTranslator, QCoreApplication, Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtWidgets import QMessageBox
from qgis.core import QgsProject

from .project.outils_dockwidget import OutilsDockwidget
from .project.connexion.connexion_dialog import connexionDialog
from .project.parametre.parametre_dialog import ParametreDialog
from .project.bureau.gestion_bureau import BureauDialog
from .project.about.about_dialog import AboutDialog
from .project.users.users import DialogUsers
from .project.connexion.init_project import InitProject
from .project.QGSFileUpdater import QGSFileUpdater
from .project.parametre.export_parametre import ExportParametre
from .project.parametre.import_parametre_dialog import ImportParametreDialog
from .project.cf.dlg_registre import DialogRegistre
from .project.exportppte.exportppte_dialog import ExportPpteATDialog
from .project.registre.registre_dialog import RegistreDialog
from .project.sql_to_csv.dlg_sql_to_csv import SqlToCsvDialog
from project.users.dataAccess.user_functionnality_access import UserAccess
from .project.layerLocation.layerFolderLocation import LayerFolderLocation
from project.import_attachment.dialog_import_attachment import DialogImportAttachment
from project.refresh_view.refresh_view import RefreshView

# Import the code for the DockWidget
import os.path

from .config import Config

# test qfield2pg
# from .project.transfert.qfield2pg import QField2Pg


class GeoSif:
    """QGIS Plugin Implementation."""

    def __init__(self, iface):
        """Constructor.

        :param iface: An interface instance that will be passed to this class
            which provides the hook by which you can manipulate the QGIS
            application at run time.
        :type iface: QgsInterface
        """
        # Save reference to the QGIS interface
        self.iface = iface

        self.iface.setProperty('geosifv2/adb_path', os.path.realpath(
            os.path.join(os.path.dirname(__file__), 'libexterne', 'platform-tools')))

        # initialize plugin directory
        self.plugin_dir = os.path.dirname(__file__)

        # initialize locale
        locale = QSettings().value('locale/userLocale')[0:2]
        locale_path = os.path.join(
            self.plugin_dir,
            'i18n',
            'GeoSif_{}.qm'.format(locale))

        if os.path.exists(locale_path):
            self.translator = QTranslator()
            self.translator.load(locale_path)
            QCoreApplication.installTranslator(self.translator)

        # Declare instance attributes
        self.actions = []
        self.menu = self.tr(u'&GeoSIF V2')
        # TODO: We are going to let the user set this up in a future iteration
        self.toolbar = self.iface.addToolBar(u'GeoSifV2')
        self.toolbar.setObjectName(u'GeoSifV2')

        # print "** INITIALIZING GeoSif"

        self.pluginIsActive = False

        self.outilsDockwidget = None
        self.config = Config()
        self.UserAccess = UserAccess()

    # noinspection PyMethodMayBeStatic

    def tr(self, message):
        """Get the translation for a string using Qt translation API.

        We implement this ourselves since we do not inherit QObject.

        :param message: String for translation.
        :type message: str, QString

        :returns: Translated version of message.
        :rtype: QString
        """
        # noinspection PyTypeChecker,PyArgumentList,PyCallByClass
        return QCoreApplication.translate('GeoSif', message)

    def add_action(
            self,
            icon_path,
            text,
            callback,
            enabled_flag=True,
            add_to_menu=True,
            add_to_toolbar=True,
            status_tip=None,
            whats_this=None,
            parent=None,
            checkable=False):

        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)
        action.setCheckable(checkable)

        if status_tip is not None:
            action.setStatusTip(status_tip)

        if whats_this is not None:
            action.setWhatsThis(whats_this)

        if add_to_toolbar:
            self.toolbar.addAction(action)

        if add_to_menu:
            self.iface.addPluginToMenu(
                self.menu,
                action)

        self.actions.append(action)

        return action

    def unittest(self):
        from project.controle.dlg_parc_admin_location import DlgParcAdminLocation

        oDlg = DlgParcAdminLocation()
        oDlg.setObjectName('geosifDockTopControle')
        self.iface.addDockWidget(Qt.TopDockWidgetArea, oDlg)
        oDlg.setFloating(True)
        geometry = oDlg.geometry()

        x = geometry.x() + round(self.iface.mainWindow().width() / 2) - oDlg.dlg_width
        y = round(self.iface.mainWindow().height() / 2) - round(oDlg.dlg_height / 2)
        oDlg.setGeometry(x, y, oDlg.dlg_width, oDlg.dlg_height)

        oDlg.showDialog()

    def initGui(self):
        """Create the menu entries and toolbar icons inside the QGIS GUI."""

        """Create the menu entries and toolbar icons inside the QGIS GUI."""
        icon_path = self.plugin_dir + '/icons/connexion.png'
        self.btn_connexion = self.add_action(
            icon_path,
            text=u'Connexion GeoSIF',
            callback=self.runConnexionDialog,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/disconnect.png'
        self.btn_disconnect = self.add_action(
            icon_path,
            text=u'Quitter',
            callback=self.runDisconnect,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/parametre_ok.png'
        self.btn_parametre = self.add_action(
            icon_path,
            text=u'Paramètres',
            callback=self.openParametre,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/desk_params.png'
        self.btn_bureau_manager = self.add_action(
            icon_path,
            text=u'Gestion des bureaux',
            callback=self.openBureauManager,
            parent=self.iface.mainWindow())

        """icon_path = self.plugin_dir + '/icons/synchronize.png'
        self.btn_data_verification=self.add_action(
            icon_path,
            text=u'Synchronisation des données',
            callback=self.openDataVerification,
            parent=self.iface.mainWindow())"""

        """icon_path = self.plugin_dir + '/icons/merge.png'
        self.btn_data_merge=self.add_action(
            icon_path,
            text=u'Fusion des retours carto de plusieurs tablettes en un seul lot',
            callback=self.openDataMerge,
            parent=self.iface.mainWindow())"""

        icon_path = self.plugin_dir + '/icons/user.png'
        self.btn_user_manager = self.add_action(
            icon_path,
            text=u'Gestion des utilisateurs',
            callback=self.openUserManager,
            parent=self.iface.mainWindow())

        """icon_path = self.plugin_dir + '/icons/group.png'
        self.btn_group_manager = self.add_action(
            icon_path,
            text=u'Gestion des profils',
            callback=self.openProfilManager,
            parent=self.iface.mainWindow())"""

        """icon_path = self.plugin_dir + '/icons/label.png'
        self.btn_label = self.add_action(
            icon_path,
            text=u'Afficher les noms des propriétaires sur les parcelles',
            callback=self.showProprio,
            parent=self.iface.mainWindow(), checkable=True)"""

        """icon_path = self.plugin_dir + '/icons/form.png'
        self.btn_pnoform = self.add_action(
            icon_path,
            text=u'Afficher les parcelles sans formulaire',
            callback=self.showPNoForm,
            parent=self.iface.mainWindow(), checkable=True)"""

        """if self.config.getMode() == 'DEV':
            icon_path = self.plugin_dir + '/icons/mFormEdit.png'
            self.btn_edit_form = self.add_action(
                icon_path,
                text=u'Edition des attributs des couches fonctionnelles',
                callback=self.openTestRjo,
                parent=self.iface.mainWindow())"""

        """if self.config.getMode() == 'DEV':
            icon_path = self.plugin_dir + '/icons/dev.png'
            self.btn_replaceQgs = self.add_action(
                icon_path,
                text=u'Remplacer paramètres en variable dans fichier gqs',
                callback=self.ReplaceQgsFile,
                parent=self.iface.mainWindow())"""

        icon_path = self.plugin_dir + '/icons/db.png'
        self.btn_showData = self.add_action(
            icon_path,
            text=u'Voir toutes les données de la base de données',
            callback=self.openAllLots,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/export.png'
        self.btn_export_params = self.add_action(
            icon_path,
            text=u'Exporter les paramètres',
            callback=self.onExportParams,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/import.png'
        self.btn_import_params = self.add_action(
            icon_path,
            text=u'Importer les paramètres',
            callback=self.onImportParams,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/clear-filter.png'
        self.btn_filter = self.add_action(
            icon_path,
            text=u'Supprimer Filtre',
            callback=self.removeFilters,
            parent=self.iface.mainWindow())

        # icon_path = self.plugin_dir + '/icons/user.png'
        # self.btn_user_id = self.add_action(
        #     icon_path,
        #     text=u'Identification utilisateur',
        #     callback=self.getUserId,
        #     parent=self.iface.mainWindow())

        """icon_path = self.plugin_dir + '/icons/user.png'
        self.btn_user_id =self.add_action(
            icon_path,
            text=u'Identification utilisateur',
            callback=self.getUserId,
            parent=self.iface.mainWindow())"""

        icon_path = self.plugin_dir + '/icons/export_pdf.png'
        self.btn_extract_user = self.add_action(
            icon_path,
            text=u'Extraction des propriétaires',
            callback=self.openExportPpte,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/form.png'
        self.btn_generate_cf = self.add_action(
            icon_path,
            text=u'Générer un CF',
            callback=self.openGenerateCF,
            parent=self.iface.mainWindow())

        """icon_path = self.plugin_dir + '/icons/mod_icon.png'
        self.btn_mode = self.add_action(
            icon_path,
            text=u'Application mode',
            callback=self.getModeApp,
            parent=self.iface.mainWindow())"""

        # icon_path = self.plugin_dir + '/icons/registre.png'
        # self.btn_generate_registre =self.add_action(
        #     icon_path,
        #     text=u'Générer un registre',
        #     callback=self.openGenerateRegistre,
        #     parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/csv.png'
        self.btn_sql_to_csv = self.add_action(
            icon_path,
            text=u'Editeur SQL',
            callback=self.openSqlEditor,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/tools.png'
        self.btn_folder_location = self.add_action(
            icon_path,
            text=u'Couche dossier location',
            callback=self.layerFolderLocation,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/info.png'
        self.btn_about = self.add_action(
            icon_path,
            text=u'À propos',
            callback=self.openAbout,
            # callback=self.unittest,
            parent=self.iface.mainWindow())

        icon_path = self.plugin_dir + '/icons/attachment.png'
        self.btn_import_attachment = self.add_action(
            icon_path,
            text=u'Import attachments',
            callback=self.onImportAttachments,
            parent=self.iface.mainWindow())
        
        icon_path = self.plugin_dir + '/icons/refresh.png'
        self.btn_refresh_view = self.add_action(
            icon_path,
            text=u'Refresh view',
            callback=self.onRefreshView,
            parent=self.iface.mainWindow())

        """if self.config.getMode() == 'DEV':
            self.btn_replaceQgs.setEnabled(True)
            self.btn_replaceQgs.setVisible(True)
        else:
            self.btn_replaceQgs.setEnabled(False)
            self.btn_replaceQgs.setVisible(False) """

        self.btn_disconnect.setEnabled(False)
        self.btn_disconnect.setVisible(False)

        # self.btn_export_params.setVisible(self.config.isAtelier())
        # self.btn_import_params.setVisible(self.config.isBureau())

        # self.btn_bureau_manager.setVisible(self.config.isAtelier())

        # self.btn_data_verification.setVisible(self.bVisibleBtnDataVerification)

        self.hideButtons()

    def setAllowedButtons(self):
        self.btn_filter.setVisible(True)
        self.btn_import_attachment.setVisible(True)

        if self.config.getMode() == 'DEV':
            self.showAllButtons()
        else:
            self.btn_parametre.setVisible(
                self.UserAccess.isAllowed("parametre"))
            self.btn_user_manager.setVisible(
                self.UserAccess.isAllowed("gestion_utilisateurs"))
            self.btn_showData.setVisible(
                self.UserAccess.isAllowed("voir_donnees_db"))
            # self.btn_filter.setVisible(self.UserAccess.isAllowed("supprimer_filtre"))
            self.btn_extract_user.setVisible(False)
            self.btn_generate_cf.setVisible(
                self.UserAccess.isAllowed("generer_cf"))
            # self.btn_generate_registre.setVisible(self.UserAccess.isAllowed("generer_registre"))
            self.btn_sql_to_csv.setVisible(
                self.UserAccess.isAllowed("sql_to_csv"))

            self.btn_folder_location.setVisible(True)

            self.btn_refresh_view.setVisible(
                self.UserAccess.isAllowed("refresh_view")
            )

            if self.config.isAtelier():
                self.btn_bureau_manager.setVisible(
                    self.UserAccess.isAllowed("gestion_bureaux"))
                self.btn_export_params.setVisible(
                    self.UserAccess.isAllowed("export_params"))
            else:
                self.btn_bureau_manager.setVisible(False)
                self.btn_export_params.setVisible(False)

            if self.config.isBureau():
                self.btn_import_params.setVisible(
                    self.UserAccess.isAllowed("import_params"))
            else:
                self.btn_import_params.setVisible(False)

    def hideButtons(self):
        self.btn_parametre.setVisible(False)
        self.btn_bureau_manager.setVisible(False)
        self.btn_user_manager.setVisible(False)
        self.btn_showData.setVisible(False)
        self.btn_export_params.setVisible(False)
        self.btn_import_params.setVisible(False)
        self.btn_filter.setVisible(False)
        self.btn_extract_user.setVisible(False)
        self.btn_generate_cf.setVisible(False)
        # self.btn_generate_registre.setVisible(False)
        self.btn_export_params.setVisible(False)
        self.btn_import_params.setVisible(False)
        self.btn_bureau_manager.setVisible(False)
        # self.btn_edit_form.setVisible(False)
        self.btn_sql_to_csv.setVisible(False)
        self.btn_folder_location.setVisible(False)
        self.btn_import_attachment.setVisible(False)
        self.btn_refresh_view.setVisible(False)

    def showAllButtons(self):
        self.btn_parametre.setVisible(True)
        self.btn_bureau_manager.setVisible(True)
        self.btn_user_manager.setVisible(True)
        self.btn_showData.setVisible(True)
        self.btn_export_params.setVisible(True)
        self.btn_import_params.setVisible(True)
        # self.btn_filter.setVisible(True)
        self.btn_extract_user.setVisible(False)
        self.btn_generate_cf.setVisible(True)
        # self.btn_generate_registre.setVisible(True)
        self.btn_export_params.setVisible(True)
        self.btn_import_params.setVisible(True)
        self.btn_bureau_manager.setVisible(True)
        # self.btn_edit_form.setVisible(True)
        self.btn_sql_to_csv.setVisible(True)
        self.btn_folder_location.setVisible(True)
        self.btn_refresh_view.setVisible(True)

    # --------------------------------------------------------------------------

    def onClosePlugin(self):
        self.pluginIsActive = False

    def unload(self):
        """Removes the plugin menu item and icon from QGIS GUI."""

        # print "** UNLOAD GeoSif"

        for action in self.actions:
            self.iface.removePluginMenu(
                self.tr(u'&GeoSIF V2'),
                action)
            self.iface.removeToolBarIcon(action)
        # remove the toolbar
        del self.toolbar

    # --------------------------------------------------------------------------

    def openAbout(self):
        self.oAboutDialog = AboutDialog(self)
        self.oAboutDialog.showDialog()

    def openSqlEditor(self):
        self.oSqlToCsvDialog = SqlToCsvDialog(self)
        self.oSqlToCsvDialog.showDialog()

    def layerFolderLocation(self):
        self.oLayerFolderLocation = LayerFolderLocation(self)
        self.oLayerFolderLocation.setIface(self.iface)
        self.oLayerFolderLocation.show()

    def showPNoForm(self):
        pass

    def showProprio(self):
        pass

    def openProfilManager(self):
        pass

    def openDataMerge(self):
        pass

    def openDataVerification(self):
        pass

    def ReplaceQgsFile(self):
        self.QGSFileUpdater = QGSFileUpdater()
        if self.QGSFileUpdater.update():
            self.QGSFileUpdater.update()
            QMessageBox.information(
                None, "Succès", "Donnée(s) modifiée(s) avec succès!", QMessageBox.Ok)
        else:
            QMessageBox.information(
                None, "Succès", "Aucune donnée(s) à modifier", QMessageBox.Ok)

    def openParametre(self):
        self.oParametreDialog = ParametreDialog(self)
        self.oParametreDialog.setWindowIcon(QIcon(u"./geosif.ico"))
        self.oParametreDialog.showDialog()

    # def runOutilsDialog(self):
    #     pass

    def runValidationDialog(self):
        pass

    def runControleDialog(self, source=None):
        pass

    def runDisconnect(self):
        if self.outilsDockwidget:
            self.outilsDockwidget.close()

        self.hideButtons()

        self.btn_connexion.setEnabled(True)
        self.btn_connexion.setVisible(True)

        self.btn_disconnect.setEnabled(False)
        self.btn_disconnect.setVisible(False)

        project = QgsProject.instance()
        project.write()
        project.clear()
        self.config.clearStorageData()

    def runConnexionDialog(self):
        dlgConnexion = connexionDialog(self)
        dlgConnexion.setWindowIcon(QIcon(u"./geosif.ico"))
        dlgConnexion.showDialog()

    def logout(self):
        pass

    def logLayerModified(self):
        pass

    def runZoom(self):
        pass

    def openUserManager(self):
        self.oDialogUsers = DialogUsers(self)
        self.oDialogUsers.setWindowIcon(QIcon(u"./geosif.ico"))
        self.oDialogUsers.showDialog()

    def openBureauManager(self):
        self.oDialogBureau = BureauDialog(self)
        self.oDialogBureau.setWindowIcon(QIcon(u"./geosif.ico"))
        # if self.outilsDockwidget:
        #     self.outilsDockwidget.close()
        if self.btn_disconnect.isVisible():
            self.oDialogBureau.dataLoaded.connect(self.runOutilsDialog)
        self.oDialogBureau.showDialog()

    def getUserId(self):
        if self.config.getUserId():
            mes = "L'id utilisateur est : "+str(self.config.getUserId())
            QMessageBox.information(None, "Succès", mes, QMessageBox.Ok)
        else:
            QMessageBox.information(
                None, "Succès", "Veuillez se reconnecter!", QMessageBox.Ok)

    def getModeApp(self):
        if self.config.isAtelier():
            mes = "Vous êtes en mode Atelier"
            QMessageBox.information(None, "Succès", mes, QMessageBox.Ok)
        elif self.config.isBureau():
            mes = "Vous êtes en mode Bureau"
            QMessageBox.information(None, "Succès", mes, QMessageBox.Ok)
        else:
            QMessageBox.information(
                None, "Succès", "Veuillez se reconnecter!", QMessageBox.Ok)

    def removeFilters(self):
        from project.utils.maptools import Maptools
        oMaptools = Maptools()
        oMaptools.removeFilters()

    def runOutilsDialog(self):
        # load QGS project
        self.init_project = InitProject(self)
        self.init_project.load()

        # load dock tools
        # if self.outilsDockwidget == None:
        #     self.outilsDockwidget = OutilsDockwidget()
        self.outilsDockwidget = OutilsDockwidget()
        self.outilsDockwidget.setIface(self.iface)

        self.iface.addDockWidget(Qt.RightDockWidgetArea, self.outilsDockwidget)
        self.outilsDockwidget.show()

    def openAllLots(self):
        from project.utils.maptools import Maptools
        oMaptools = Maptools()
        oMaptools.showAllData()

    def openTestRjo(self, checked):
        """from .project.bureau.create_lot.create_lot_dialog import CreateLotDialog
        CreateLotDialog(self).showDialog()"""

        import tempfile
        from qgis.utils import iface
        from qgis.PyQt.QtWidgets import QMessageBox
        from .project.transfert.sendonmobile import SendingProtocole
        from .project.transfert.qfield2pg import QField2Pg
        from .project.controle.dlgcontrole import ControleDialog

        ControleDialog().showDialog("controle_geom")

        """path_gpkg = tempfile.mkdtemp()
        adb_path = iface.property('geosifv2/adb_path')

        sp = SendingProtocole()
        sp.setADB(os.path.join(adb_path, 'adb.exe'))

        if not sp.isMobileConnected():
            QMessageBox.warning(None, "Erreur", u"La tablette n'est pas connectée ou n'est pas en mode développeur", QMessageBox.Ok)
            return False

        if not sp.isPathQFieldExist():
            QMessageBox.warning(None, "Erreur",
                                u"Le répertoire '%s' n'est pas présent sur la tablette ou ne contient pas les bons fichiers." % sp.getRepositoryMobileQfield(),
                                QMessageBox.Ok)
            return False

        sp.transfertQGis(path_gpkg)

        path_gpkg = "%s/qfield" % path_gpkg"""

        """params = {
            'only_insert': True,
            'lot': [{'name': 'Mahasolo_Tsarahoby_Antaninandro', 'id_lot': '010021141'}]
        }

        path_gpkg = "D:/_Projets/GEOSIF/qfield"

        qfield2pg = QField2Pg(path_gpkg)
        id_lots = qfield2pg.save(params)

        iface.mapCanvas().refreshAllLayers()"""

        """from project.utils.maptools import Maptools
        from .project.controle.dlgcontrole import ControleDialog

        if not Maptools().getLayerFromTable("parcelle"):
            QMessageBox.warning(self.outilsDockwidget, "Erreur", "Couche parcelle non trouvée !", QMessageBox.Ok)
            return

        self.controleDialog = ControleDialog()
        self.controleDialog.showDialog("parc_form")"""

        # from .project.edition.fiche.edit_fiche import EditFiche
        #
        # EditFiche().openFicheEdit("010010020", "public.parcelle")

        # from .project.bureau.import_lot_terrain.import_lot_terrain_dialog import ImportLotTerrainDialog
        #
        # self.tl = ImportLotTerrainDialog()
        # self.tl.show()

    def onExportParams(self):
        oExportParametre = ExportParametre()
        oExportParametre.launch()

    def onImportParams(self):
        self.oImportParametreDialog = ImportParametreDialog()
        self.oImportParametreDialog.show()

    def openGenerateCF(self):
        self.oDialogRegistre = DialogRegistre(self)
        self.oDialogRegistre.show()

    def openExportPpte(self):
        self.oExportPpte = ExportPpteATDialog(self)
        self.oExportPpte.show()

    def openGenerateRegistre(self):
        self.oRegistreDialog = RegistreDialog(self)
        self.oRegistreDialog.show()

    def onImportAttachments(self):
        self.oDialogImportAttachment = DialogImportAttachment()
        self.oDialogImportAttachment.show()

    def onRefreshView(self):
        self.oRefreshView = RefreshView()
        self.oRefreshView.launch()
