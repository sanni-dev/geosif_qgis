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
from .fpdf2 import PDF


class ExportPDF:
    def __init__(self):
        pass
        
    def setData(self, data):
        self.data = data
        
    def getData(self):
        return self.data
        
    def create(self, path_output):
        data = self.getData()
        
        data_as_dict = self.formatData(data)
        
        text_head_foot = self.getHeadFoot(data)
        
        pdf = PDF('L')   
        pdf.setHeader(text_head_foot['header'])
        pdf.setFooter(text_head_foot['footer'])
        pdf.add_page()

        pdf.create_table(table_data = data_as_dict,title='',align_header='C', align_data='C', cell_width=[23,23,10,35,45,45,36,60], x_start='C')

        # signature fin de page
        pdf.ln(10)
        pdf.set_font('Arial', 'B', 12)
        x_start = pdf.get_x()        
        pdf.cell(278, 30, "", 1, 0)      
        
        pdf.set_x(x_start)
        pdf.cell(90, 10, "Bimenyeshejwe ku wa")
        pdf.cell(100, 10, "Amazina ya Musitanteri wa Komine")
        pdf.cell(90, 10, "Umukono n'ikidodo")
        
        pdf.output(path_output)
        
    def getHeadFoot(self, data):
        header = "REPUBULIKA Y'UBURUNDI \t\t\t\t\t INTARA : %s \t\t\t\t\t KOMINE : %s \t\t\t\t\t IGISATA NTUNGANYAMATONGO CA KOMINE" % (data['province'], data['commune'])
    
        footer = [
            "%s Menya Neza : ", 
            "Ukwiyamiriza itangwa ry'urwo rupapuro canke ugusaba ko handikwako ubundi bubasha umuntu afise kuri iri tongo bigirirwa mu biro vy'Igisata Ntunganyamatongo mu kiringo kitarenza imisi mirongo itatu (30)", 
            "uhereye ku musi iri tangazo ryatereweko umukono."
        ]
        
        return {"header": header, "footer": footer}
        
    def formatData(self, data):
        res = {
            "Umutumba": [self.getValueByKey(dt, 'colline') for dt in data['data']],
            "Agacimbiri": [self.getValueByKey(dt, 'sous_colline') for dt in data['data']],
            "Lot": [self.getValueByKey(dt, 'lot') for dt in data['data']],
            "Inomero y'itongo \n(Code Barre)": [self.getValueByKey(dt, 'code_bar') for dt in data['data']],
            "Amazina ya Nyene Itongo": [self.getValueByKey(dt, 'demandeur') for dt in data['data']],
            "Amazina y'uwo babiranye": [self.getValueByKey(dt, 'conjoint') for dt in data['data']],
            "Italiki y'igenzurwa ry'itongo": [self.getValueByKey(dt, 'date_collecte') for dt in data['data']],
            "Ingingo y'umugwi Ngenzuramatongo": [self.getValueByKey(dt, 'decision') for dt in data['data']]
        }

        return res
    
    def getValueByKey(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() and dctData[key] is not None else ' '

"""
data = {
    "province": "Bujumbura",
    "commune": "Isare",
    "data": [{
        "colline": "Karunga",
        "sous_colline": "Kindobwe",
        "lot": "2",
        "code_bar": "201070595",
        "demandeur": "Manirambona Frédéric",
        "conjoint": "Nizigiyimana Imelde",
        "date_collecte": "14/09/2021",
        "decision": "Urupapuro Ndangatongo rwotangwa"
    },{
        "colline": "Karunga",
        "sous_colline": "Kindobwe",
        "lot": "2",
        "code_bar": "201070371",
        "demandeur": "Hategekiman Jean Bosco",
        "conjoint": "Ndayishimiye Jacqueline",
        "date_collecte": "09/09/2021",
        "decision": "Urupapuro Ndangatongo rwotangwa"
    }]
}
file_output = "D:\\python\\qgs\\affichage.pdf"  

pdf = ExportPDF()
pdf.setData(data)
pdf.create(file_output)
"""

    
    
