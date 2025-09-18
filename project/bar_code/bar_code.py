# -*- coding: utf-8 -*-

import os
import uuid

from pathlib import Path

from fpdf import FPDF
from os import listdir
from os.path import isfile, join
import pathlib
import json


class BarCode:
    
    barcodePerImage = 1

    def __init__(self, idLot, destDir):
        self.idLot = idLot
        self.destDir = destDir
    
    def getDestinationDir(self):
        return self.destDir
    
    def getNumberBarcodePerImage(self):
        return self.barcodePerImage
    
    def generateNumero(self, num):
        return '{}{}'.format(
            self.idLot,
            str(num).zfill(5)
        )
    
    def getUniqName(self):
        return uuid.uuid4().hex
    
    def getFont(self):
        return os.path.join(os.path.dirname(__file__), 'repository', 'font', 'times.ttf')
    
    def generateBarCode(self, code):
        import barcode
        from barcode.writer import ImageWriter

        imgPath = os.path.join(self.getDestinationDir(), self.getUniqName())

        oBarcode = barcode.get('code128', code, writer=ImageWriter()) 
        return oBarcode.save(imgPath, {
            'module_width' : 0.25,
            'write_text': False
        })
    
    def formatCode(self, code):
        return '{} {} {} {}'.format(
            code[0:2],
            code[2:5],
            code[5:9],
            code[9:],
        )
    
    def mergeBarCodeWithInfo(self, imgBarCodePath, code):
        from PIL import (
            Image, 
            ImageDraw, 
            ImageFont
        ) 

        oBarCodeImg = Image.open(imgBarCodePath)
        width, height = oBarCodeImg.size

        height += 100

        oNewImg = Image.new('RGB', (width, height), (255, 255, 255))
        oNewImg.paste(oBarCodeImg, (0, 50))

        oDdraw = ImageDraw.Draw(oNewImg)
        oFont = ImageFont.truetype(self.getFont(), 40)
        oDdraw.text( (70, 7.5), 'ate bur lot par', fill=(0, 0, 0), font=oFont)
        oDdraw.text( (42.5, height - 52.5), self.formatCode(code), fill=(0, 0, 0), font=oFont)

        imgPath = os.path.join(self.getDestinationDir(), '{}.png'.format(code))
        oNewImg.save(imgPath, 'PNG')

        oBarCodeImg.close()
        os.unlink(imgBarCodePath)

        return imgPath
    
    def generate(self, numStart, numEnd):
        lastIndice = numEnd - 1
        lstImgPath = []

        for i in range(numStart, numEnd):
            numero = self.generateNumero(i)
            
            imgBarCodePath = self.generateBarCode(numero)
            if not (imgBarCodePath and os.path.exists(imgBarCodePath)) :
                continue
            
            imgPath = self.mergeBarCodeWithInfo(imgBarCodePath, numero)
            if not os.path.exists(imgPath):
                continue
            
            barcodePerImage = self.getNumberBarcodePerImage()
            if barcodePerImage == 1:
                continue

            lstImgPath.append(imgPath)

            countLstImgPath = len(lstImgPath)
            if countLstImgPath == barcodePerImage or (i == lastIndice and countLstImgPath > 1):
                self.mergeImage(lstImgPath)
                lstImgPath = []

        files = [f for f in listdir(self.getDestinationDir()) if isfile(join(self.getDestinationDir(), f))]

        self.generateNewPdf(files)

        return True
    
    def mergeImage(self, lstImgPath):
        if not lstImgPath:
            return False
        
        from PIL import Image
        
        oFirstImg = Image.open(lstImgPath[0])
        width, height = oFirstImg.size

        countImg = len(lstImgPath)

        oNewImg = Image.new('RGB',(countImg * width, height), (250,250,250))
        oNewImg.paste(oFirstImg, (0,0))

        for i in range(1, countImg):
            oNewImg.paste(Image.open(lstImgPath[i]), (i * width,0))

        lstName = [Path(imgPath).stem for imgPath in lstImgPath]

        oNewImg.save(os.path.join(self.getDestinationDir(), '{}.png'.format(
            '_'.join(lstName)
        )))

        self.removeImage(lstImgPath)
    
    def removeImage(self, lstImgPath):
        for imgPath in lstImgPath:
            if os.path.exists(imgPath):
                os.unlink(imgPath)

    def checkIfPdfExist(self, files):
        lst_png_files = []
        lst_name = []
        for file in files:
            base_name, extension = os.path.splitext(file)
            if extension == ".png":
                lst_png_files.append(file)
                lst_name.append(base_name)

        return lst_png_files, lst_name
    
    def initializePdf(self, form):
        pdf = FPDF(orientation='P', unit='mm', format=form)
        pdf.add_page()
        pdf.set_text_color(255, 255, 255)
        return pdf
    
    def makeOnlyPdf(self, cols, files, pdf):
        id_lot = self.idLot
        files, file_names = self.checkIfPdfExist(files)
        nb_file = len(files)
        parc_min = file_names[0][-5:]
        x = 0
        y = 0
        cpt = 0 # pair

        for i, file in enumerate(files):
            for j in range(0, cols):
                pdf.image(self.getDestinationDir()+'/'+file,  x = x, y = y, w = 52.5, h = 29.7)
                x += 51
            x = 0 if cpt % 2 == 0 else 102
            y += 29
            parc_max = file_names[i][-5:]
            if y > 261 and nb_file > 10:
                x = 102
                y = 0
                # if cpt impair
                if cpt % 2 != 0:
                    pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))
                    pdf = self.initializePdf('A4')
                    if nb_file > 20:
                        if i < nb_file - 1:
                            parc_min = file_names[i+1][-5:]
                    x = 0
                    y = 0
                cpt += 1

            if os.path.exists(self.getDestinationDir()+'/'+file):
                os.remove(self.getDestinationDir()+'/'+file)

        if not os.path.exists(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max)):
            pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))

        return True
    
    def makeManyPdf(self, cols, files, pdf):
        id_lot = self.idLot
        files, file_names = self.checkIfPdfExist(files)
        # print("files: ",files)
        # print("files names: ",file_names)
        nb_file = len(files)
        # print("nb files: ",nb_file)
        parc_min = file_names[0][-5:]
        x = 0
        y = 0

        for i, file in enumerate(files):
            # print("i: ",i)
            for j in range(0, cols):
                pdf.image(self.getDestinationDir()+'/'+file,  x = x, y = y, w = 52.5, h = 29.7)
                x += 51
            x = 0
            y += 29
            parc_max = file_names[i][-5:]
            if y > 261 and nb_file > 10:
                x = 0
                y = 0
                pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))
                # print("pdf pour ",parc_min, "et ",parc_max)
                if cols == 1:
                    pdf = self.initializePdf((54, 297))
                elif cols == 3:
                    pdf = self.initializePdf((157, 297))
                else:
                    pdf = self.initializePdf('A4')
                if i < nb_file - 1:
                    parc_min = file_names[i+1][-5:]

            if os.path.exists(self.getDestinationDir()+'/'+file):
                # print("deleted ",file, "indice ",i)
                os.remove(self.getDestinationDir()+'/'+file)
            
        if not os.path.exists(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max)):
            pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))
            # print("pdf pour ",parc_min, "et ",parc_max)

        return True
    
    def generateNewPdf(self, files):
        cols = 4
        file_name = 'application.json'
        if self.read(file_name):
            dctParms = self.read(file_name)
            cols = int(self.getKeyValue(dctParms, "cols_pdf")) 
        
        if cols == 1:
            pdf = self.initializePdf((54, 297))
        elif cols == 3:
            pdf = self.initializePdf((157, 297))
        else:
            pdf = self.initializePdf('A4')

        # Make pdf
        if cols == 2:
            self.makeOnlyPdf(cols, files, pdf)
        else:
            self.makeManyPdf(cols, files, pdf)

    def getKeyValue(self, dctData, key):
        return dctData[key] if isinstance(dctData, dict) and key in dctData.keys() else "4"
        
    def getDir(self):
        dir = os.path.join(os.environ['ALLUSERSPROFILE'], u"GeoSIF-V2")
        pathlib.Path(dir).mkdir(parents=True, exist_ok=True)
        return dir
    
    def read(self, fileName):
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


    def generatePDF(self, files):
        cols = 2
        id_lot = self.idLot
        files, file_names = self.checkIfPdfExist(files)

        pdf = FPDF(orientation='P', unit='mm', format='A4')
        pdf.add_page()
        # pdf.set_font('helvetica', 'B', 10)
        pdf.set_text_color(255, 255, 255)

        x,y = 0,0
        nb_file = len(files)
        parc_min = file_names[0][-5:]

        for i, file in enumerate(files):
            for j in range(0, cols):
                pdf.image(self.getDestinationDir()+'/'+file,  x = x, y = y, w = 52.5, h = 29.7)
                x += 51
            x = 0
            y += 29
            parc_max = file_names[i][-5:]
            if y > 261 and nb_file > 10:
                x = 0
                y = 0
                pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))
                pdf = FPDF(orientation='P', unit='mm', format='A4')
                pdf.add_page()
                #♥pdf.set_font('helvetica', 'B', 10)
                pdf.set_text_color(255, 255, 255)
                parc_min = file_names[i+1][-5:]

            if os.path.exists(self.getDestinationDir()+'/'+file):
                os.remove(self.getDestinationDir()+'/'+file)
            
        pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))

        # cpt = 0 # compteur pair
        # for i, file in enumerate(files):
        #     for j in range(0, cols):
        #         pdf.image(self.getDestinationDir()+'/'+file,  x = x, y = y, w = 52.5, h = 29.7)
        #         x += 51
        #     x = 0 if cpt % 2 == 0 else 102
        #     y += 29
        #     parc_max = file_names[i][-5:]
        #     if y > 261 and nb_file > 10:
        #         x = 102
        #         y = 0
        #         if cpt % 2 != 0: # if compteur impair
        #             pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))
        #             pdf = FPDF(orientation='P', unit='mm', format='A4')
        #             pdf.add_page()
        #             #♥pdf.set_font('helvetica', 'B', 10)
        #             pdf.set_text_color(255, 255, 255)
        #             if nb_file > 20:
        #                 parc_min = file_names[i+1][-5:]
        #             x,y = 0,0
        #         cpt += 1

        #     if os.path.exists(self.getDestinationDir()+'/'+file):
        #         os.remove(self.getDestinationDir()+'/'+file)
            
        # pdf.output(self.getDestinationDir()+'/'+'CB_{}_{}_{}.pdf'.format(id_lot,parc_min,parc_max))

        
        