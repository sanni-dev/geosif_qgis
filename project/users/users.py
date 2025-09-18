import os
import requests

from config import Config

from project.utils.db import Db

from .dlpass import DialogAtUserPass
from .dlaccess import DialogAtUserAccess

from PyQt5 import uic
from PyQt5.QtWidgets import (QDialog, QMessageBox, QCheckBox, QTableWidgetItem, QPushButton, QWidget, QHBoxLayout, QLineEdit)
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt

pluginPath = os.path.split(os.path.dirname(__file__))[0]
FORM_CLASS, _ = uic.loadUiType(os.path.join(pluginPath, '..', 'ui', 'users', 'users.ui'))

class DialogUsers(QDialog, FORM_CLASS):
    def __init__(self, geosif):
        """Constructor."""
        super(DialogUsers, self).__init__(None)
        self.setupUi(self)
        self.geosif = geosif
        self.config = Config()
        self.db = Db()
        self.setSignal()
        self.manageView()

        self.border_styles = {
            'txt_nom_user_2': self.txt_nom_user_2.styleSheet(),
            'txt_login_user_2': self.txt_login_user_2.styleSheet(),
        }

    def manageView(self):
        self.loadGroup()
        self.loadUser()

    def createUser(self):
        name = self.txt_nom_user_2.text()
        first_name = self.txt_prenom_user_2.text()
        login = self.txt_login_user_2.text()
        isActive = True if self.rd_actif_2.isChecked() else False
        label_id = self.label_id.text()
        label_group = self.label_group_label.text()

        if label_id:
            if self.txt_nom_user_2.text().strip() != "" and self.txt_prenom_user_2.text().strip() != "" and self.txt_login_user_2.text().strip() != "":
                
                token = self.config.getUserToken()

                headers = {"Authorization": "Bearer {}".format(token)}

                response = requests.put(f'{str(self.config.getUrlWebservice())}users/update/{label_id}', data={
                'name': name,
                'first_name': first_name,
                'username': login,
                'is_active': isActive
                }, headers=headers)

                if response.status_code == 200:
                    updateTrue = self.updateGroupForUser(label_id, label_group)
                    if not updateTrue:
                        self.addGroupToUser(label_id, label_group)
                    self.refresh()
                elif response.status_code == 401:
                    self.showMessageBox('Veuillez vous connecter pour effectuer cette opération!')
                    self.refresh()
                else:
                    self.showMessageBox('La modification utilisateur a échoué!')
                    self.refresh()
            else:
                self.emptyFields()
        else:
            if self.txt_nom_user_2.text().strip() != "" and self.txt_prenom_user_2.text().strip() != "" and self.txt_login_user_2.text().strip() != "":
                
                response = requests.post(f'{str(self.config.getUrlWebservice())}users/register', data={
                'name': name,
                'first_name': first_name,
                'username': login,
                'is_active': isActive
                })                    

                if response.status_code == 200:
                    user_id = response.json()['id']
                    groupe_id = self.label_group_label.text()

                    resInsertToGroup = self.addGroupToUser(user_id, groupe_id)

                    if resInsertToGroup:
                        self.refresh()
                elif response.status_code == 400:
                    self.showMessageBox('Le nom d\'utilisateur est déjà pris!')
                else:
                    self.showMessageBox('La création utilisateur a échoué!')
                    self.refresh()
            else:
                self.emptyFields()

    def removeRow(self, id_text):
        reply = QMessageBox.question(None, 'Confirmation',
                                           "Voulez-vous vraiment supprimer ces données ?",
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            token = self.config.getUserToken()

            headers = {"Authorization": "Bearer {}".format(token)}
            response = requests.delete(f'{str(self.config.getUrlWebservice())}users/delete/{id_text}', headers=headers)
            
            if response.status_code == 200:
                self.refresh()
                return True
            elif response.status_code == 401:
                self.showMessageBox('Veuillez vous connecter pour effectuer cette opération!')
                self.refresh()
                return False
            else:
                self.showMessageBox('La suppression utilisateur a échoué!')
                self.refresh()
                return False
        
    def updateRow(self, id_text, row_number):
        login = self.table_list_user.item(row_number, 1).text()
        name = self.table_list_user.item(row_number, 2).text()
        first_name = self.table_list_user.item(row_number, 3).text()
        isActive = self.table_list_user.item(row_number, 4).text()

        self.label_id.setText(str(id_text))
        self.txt_login_user_2.setText(login)
        self.txt_nom_user_2.setText(name)
        self.txt_prenom_user_2.setText(first_name)
        self.rd_actif_2.setChecked(isActive == 'Actif')
        self.rd_inactif_2.setChecked(isActive == 'Inactif')

        groupe_label = self.getGroupByIdUser(id_text)
        if groupe_label:
            self.label_group_label.setText(str(groupe_label[0]))

            for i in range(self.table_groupe_user.rowCount()):
                checkBox_widget = self.table_groupe_user.cellWidget(i, 0)
                checkbox = checkBox_widget.findChild(QCheckBox)
                groupe_name = self.table_groupe_user.item(i, 1).text()
                
                if groupe_name == groupe_label[1]:
                    checkbox.setCheckState(Qt.Checked)
                else:
                    checkbox.setCheckState(Qt.Unchecked)
        else:
            self.label_group_label.setText('')
            for i in range(self.table_groupe_user.rowCount()):
                checkBox_widget = self.table_groupe_user.cellWidget(i, 0)
                checkbox = checkBox_widget.findChild(QCheckBox)
                checkbox.setCheckState(Qt.Unchecked)

    def openUpdateAccessDialog(self, id, label):
        self.dlgAccess = DialogAtUserAccess(self.geosif, id, label)
        self.dlgAccess.show()

        return True

    def openUpdatePasswordDialog(self, id_text):        
        self.dlgPass = DialogAtUserPass(self.geosif, id_text)
        self.dlgPass.show()
        
        self.refresh()
        return True

    def loadGroup(self):
        sql = """
            SELECT * FROM public.groupe
            ORDER BY id
        """

        res = self.db.selectAsArray(sql)

        self.table_groupe_user.setColumnWidth(0, 70)
        self.table_groupe_user.setColumnWidth(1, 145)
        self.table_groupe_user.setColumnWidth(2, 70)

        if not res or len(res) == 0:
            return False

        for row_number, row_data in enumerate(res):
            self.table_groupe_user.insertRow(row_number)

            checkBox_widget = QWidget()

            checkBox_layout = QHBoxLayout(checkBox_widget)
            checkBox_layout.setAlignment(Qt.AlignLeft)
            checkBox_layout.setContentsMargins(27, 0, 0, 0)

            checkBox = QCheckBox()
            checkBox.setChecked(False)

            checkBox.id = row_data['id']

            checkBox.clicked.connect(self.checkboxStateChanged)

            checkBox_layout.addWidget(checkBox)

            self.table_groupe_user.setCellWidget(row_number, 0, checkBox_widget)
            self.table_groupe_user.setItem(row_number, 1, QTableWidgetItem(str(row_data['label'])))

            
            icons_path = os.path.join(os.path.dirname(__file__), '..', '..', 'icons')

            button_widget = QWidget()

            button_layout = QHBoxLayout(button_widget)
            button_layout.setAlignment(Qt.AlignLeft)
            button_layout.setContentsMargins(25, 0, 0, 0)
            
            btn_access = QPushButton()
            btn_access.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'edit.png')
            btn_access.setIcon(QIcon(edit_icon_path))
            btn_access.clicked.connect(lambda checked, id=row_data['id'], label=row_data['label']: self.openUpdateAccessDialog(id, label))
            btn_access.setFixedSize(25, 25)
            button_layout.addWidget(btn_access)

            self.table_groupe_user.setCellWidget(row_number, 2, button_widget)        

        return True
    
    def checkboxStateChanged(self, state):
        checked_ids = []
        sender_checkbox = self.sender()

        for row_number in range(self.table_groupe_user.rowCount()):
            checkBox_widget = self.table_groupe_user.cellWidget(row_number, 0)
            checkBox = checkBox_widget.findChild(QCheckBox)

            if checkBox is sender_checkbox:
                continue

            checkBox.setChecked(False)

        if sender_checkbox.isChecked():
            checked_ids.append(sender_checkbox.id)
            self.label_group_label.setText(str(sender_checkbox.id))
        else:
            self.label_group_label.setText('')
    
    def loadUser(self):
        sql = """
            SELECT * FROM users_user
            ORDER BY id
        """

        res = self.db.selectAsArray(sql)

        self.table_list_user.setColumnWidth(0, 65)
        self.table_list_user.setColumnWidth(1, 125)
        self.table_list_user.setColumnWidth(2, 150)
        self.table_list_user.setColumnWidth(3, 150)
        self.table_list_user.setColumnWidth(4, 70)
        self.table_list_user.setColumnWidth(5, 150)
        self.table_list_user.setColumnWidth(6, 125)

        if not res or len(res) == 0:
            return False

        for row_number, row_data in enumerate(res):
            self.table_list_user.insertRow(row_number)

            self.table_list_user.setItem(row_number, 0, QTableWidgetItem(str(row_data['id'])))
            self.table_list_user.setItem(row_number, 1, QTableWidgetItem(str(row_data['username'])))
            self.table_list_user.setItem(row_number, 2, QTableWidgetItem(str(row_data['name'])))
            self.table_list_user.setItem(row_number, 3, QTableWidgetItem(str(row_data['first_name'])))
            if row_data['is_active'] == True:
                self.table_list_user.setItem(row_number, 4, QTableWidgetItem("Actif"))
            else:
                self.table_list_user.setItem(row_number, 4, QTableWidgetItem("Inactif"))

            id_text = row_data['id']

            user_group = self.getGroupByIdUser(id_text)

            if user_group == False:
                pass
            else:
                self.table_list_user.setItem(row_number, 5, QTableWidgetItem(str(user_group[1])))

            icons_path = os.path.join(os.path.dirname(__file__), '..', '..', 'icons')

            button_widget = QWidget()

            button_layout = QHBoxLayout(button_widget)
            button_layout.setAlignment(Qt.AlignLeft)
            button_layout.setContentsMargins(20, 0, 0, 0)

            btn_update_pwd = QPushButton()
            btn_update_pwd.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'key.png')
            btn_update_pwd.setIcon(QIcon(edit_icon_path))
            btn_update_pwd.clicked.connect(lambda checked, id_text=id_text: self.openUpdatePasswordDialog(id_text))
            btn_update_pwd.setFixedSize(25, 25)
            button_layout.addWidget(btn_update_pwd)

            btn_update = QPushButton()
            btn_update.setFlat(True)
            edit_icon_path = os.path.join(icons_path, 'edit.png')
            btn_update.setIcon(QIcon(edit_icon_path))

            # if id_text != self.config.getUserId():
            #     btn_update.setEnabled(False)

            btn_update.clicked.connect(lambda checked, id_text=id_text, row_number=row_number: self.updateRow(id_text, row_number))
            btn_update.setFixedSize(25, 25)
            button_layout.addWidget(btn_update)

            btn_remove = QPushButton()
            btn_remove.setFlat(True)
            remove_icon_path = os.path.join(icons_path, 'mActionDeleteSelectedFeatures.png')
            btn_remove.setIcon(QIcon(remove_icon_path))

            # if id_text == self.config.getUserId():
            #     btn_remove.setEnabled(False)

            btn_remove.clicked.connect(lambda checked, id_text=id_text: self.removeRow(id_text))
            btn_remove.setFixedSize(25, 25)
            button_layout.addWidget(btn_remove)

            self.table_list_user.setCellWidget(row_number, 6, button_widget)

            self.table_list_user.item(row_number, 0).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table_list_user.item(row_number, 1).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table_list_user.item(row_number, 2).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table_list_user.item(row_number, 3).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            self.table_list_user.item(row_number, 4).setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

        return True
    
    def addGroupToUser(self, user_id, group_id):
        if group_id == '':
            self.deleteGroupFromUser(user_id)
            return True

        sql = """
                INSERT INTO public.user_groupe(user_id, groupe_id)
	            VALUES ({0}, {1});
            """.format(user_id, group_id)

        res = self.db.query(sql)
        if not res:
            return False
            
        return True
    
    def updateGroupForUser(self, user_id, group_id):
        userInUserGroup = self.isUserInUserGroup(user_id)

        if not userInUserGroup:
            return False
        
        if group_id == '':
            self.deleteGroupFromUser(user_id)
            return True
        
        sql = """
                UPDATE user_groupe
                SET groupe_id={1}
                WHERE user_id={0};
            """.format(user_id, group_id)

        res = self.db.query(sql)

        if not res:
            return False
            
        return True
    
    def deleteGroupFromUser(self, user_id):
        sql = """
            DELETE FROM public.user_groupe
            WHERE user_id = {0}
        """.format(user_id)

        res = self.db.query(sql)
        if not res:
            return False

        return True
    
    def isUserInUserGroup(self, user_id):
        sql = """
                SELECT *
                FROM user_groupe
                WHERE user_id={0};
            """.format(user_id)

        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False
            
        return True
    
    def getGroupByIdUser(self, userId):
        sql = """
            SELECT g.id, g.label FROM groupe g
            INNER JOIN user_groupe ug ON ug.groupe_id = g.id 
            WHERE ug.user_id = %s
        """ % userId

        res = self.db.selectAsArray(sql)

        if not res or len(res) == 0:
            return False

        groupe_id = res[0]["id"]
        groupe_label = res[0]["label"]

        groupe = [groupe_id, groupe_label]

        return groupe
    
    def emptyFields(self):
        if self.txt_login_user_2.text() == "":
            self.txt_login_user_2.setStyleSheet("border: 1px solid red;")
        elif self.txt_nom_user_2.text() == "":
            self.txt_nom_user_2.setStyleSheet("border: 1px solid red;")
        elif self.txt_prenom_user_2.text() == "":
            self.txt_prenom_user_2.setStyleSheet("border: 1px solid red;")

    def normalFields(self):
        for field_name, border_style in self.border_styles.items():
            getattr(self, field_name).setStyleSheet(border_style)

    def cancel(self):
        self.label_id.clear()
        self.label_group_label.clear()
        self.txt_nom_user_2.clear()
        self.txt_prenom_user_2.clear()
        self.txt_login_user_2.clear()
        self.rd_actif_2.setChecked(True)

    def showMessageBox(self, message):
        msgBox = QMessageBox()
        msgBox.setText(message)
        msgBox.exec_()

    def refresh(self):
        self.table_list_user.setRowCount(0)
        self.table_groupe_user.setRowCount(0)
        self.manageView()
        self.normalFields()
        self.cancel()

    def setSignal(self):
        self.btn_save_user.clicked.connect(self.createUser)
        self.btn_cancel_user.clicked.connect(self.refresh)        

    def showDialog(self):
        self.show()