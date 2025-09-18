# -*- coding: utf-8 -*-
"""
/***************************************************************************
 controle_dialog
                                 A QGIS plugin
 GEOSIF
                             -------------------
        begin                : 2021-09-23
        git sha              : $Format:%H$
        copyright            : (C) 2019 by Z-It
        email                : info@z-it.com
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
from config import Config
class Sheet:

    def __init__(self):
        self.config = Config()

    def openSheet(self, idkoboformdata):
        if idkoboformdata is None:
            return False
        
        url = self.config.getUrlWebApp() + "fiche/?id=[idkoboformdata]"
        url = url.replace("[idkoboformdata]", str(idkoboformdata))

        import webbrowser
        webbrowser.open(url)

        return True