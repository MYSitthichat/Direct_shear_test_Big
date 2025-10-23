from PySide6.QtWidgets import QMainWindow
from view.main_frame import Ui_TESTER


class MainWindow(QMainWindow,Ui_TESTER):
    def __init__(self,parent=None):
        super(MainWindow, self).__init__(parent)
        self.setupUi(self)   
    
    def Show(self):
        self.show()
    
    def config_parameter_setting(self):
        self.setting_limit_force_x_lineEdit.setEnabled(True)
        self.setting_limit_force_y_lineEdit.setEnabled(True)
        self.setting_limit_dis_x_lineEdit.setEnabled(True)
        self.setting_limit_dis_y_lineEdit.setEnabled(True)
        self.setting_limit_area_lineEdit.setEnabled(True)
        self.setting_limit_config_pushButton.setEnabled(False)
        self.setting_limit_save_pushButton.setEnabled(True)
        
    def save_parameter_setting(self):
        self.setting_limit_force_x_lineEdit.setEnabled(False)
        self.setting_limit_force_y_lineEdit.setEnabled(False)
        self.setting_limit_dis_x_lineEdit.setEnabled(False)
        self.setting_limit_dis_y_lineEdit.setEnabled(False)
        self.setting_limit_area_lineEdit.setEnabled(False)
        self.setting_limit_config_pushButton.setEnabled(True)
        self.setting_limit_save_pushButton.setEnabled(False)