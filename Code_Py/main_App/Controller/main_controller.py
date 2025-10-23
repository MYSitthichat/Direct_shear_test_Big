from view.view_main_frame import MainWindow
from Controller.check_comport_controller import SerialPortChecker
from PySide6.QtCore import Slot , QObject
from Controller.PLC_controller import Read_PLC_Thread
from Controller.loadcell_Y import Read_loadcell_Y_Thread
from Controller.loadcell_X import Read_loadcell_X_Thread
from Controller.databass_controller import DatabassController
from Controller.speed_controller import Speed_motor_Thread
import csv
from PySide6.QtWidgets import QFileDialog,QMessageBox
from threading import Thread
import time
from datetime import datetime


class MainController(QObject):
    
    def __init__(self):
        super(MainController, self).__init__()
        self.main_window = MainWindow()
        self.check_port_controller = SerialPortChecker()
        self.databass_controller = DatabassController()
        self.speed = Speed_motor_Thread()
        self.read_plc_thread = Read_PLC_Thread(lvdt_device=None)
        self.read_loadcell_y_thread = Read_loadcell_Y_Thread(loadcell_y_device=None)
        self.read_loadcell_x_thread = Read_loadcell_X_Thread(loadcell_x_device=None)
        self.plc_status = False
        self.loadcell_y_status = False
        self.loadcell_x_status = False
        self.dis_x = 0.0
        self.dis_y = 0.0
        self.loadcell_y = 0.0
        self.loadcell_x = 0.0
        # object for test
        self.start_loop_mono_test = False
        self.start_thread_mono = None 
        # object for set zero
        self.zero_dis_x = 0.0
        self.zero_dis_y = 0.0
        # Point 1 (Low Point)
        self.MM_1 = 0.0
        self.RAW_1 = 15  # ค่าดิบที่อ่านได้ ณ 0.0 mm
        # Point 2 (High Point)
        self.MM_2 = 100.0
        self.RAW_2 = 4015 # ค่าดิบที่อ่านได้ ณ 100.0 mm
        
        # object_export_data
        self.allow_export_data = False
        
        # object wait for time to test
        self.wait_time_to_test = 0
        
        # objecr k pushbutton 
        self.k_setting_success = False
        self.default_k_param = 0
        
        # ==========================================================================
        # port checking thread
        self.check_port_controller.start()
        self.check_port_controller.ports_updated.connect(self.port_updated)
        # read plc thread
        self.read_plc_thread.status_port.connect(self.status_port_plc)
        self.read_plc_thread.data_received.connect(self.update_plc_data)
        # read loadcell y thread
        self.read_loadcell_y_thread.status_port.connect(self.status_port_loadcell_y)
        self.read_loadcell_y_thread.data_received.connect(self.update_loadcell_y_data)
        # read loadcell x thread
        self.read_loadcell_x_thread.status_port.connect(self.status_port_loadcell_x)
        self.read_loadcell_x_thread.data_received.connect(self.update_loadcell_x_data)
        # Databass controller
        self.databass_controller.create_databass()
        self.databass_controller.check_record_setting()
        self.show_parameter()
        self.main_window.save_parameter_setting()
        # ============================ Button action object =============================
        self.main_window.con_pushButton.clicked.connect(self.connect_button)
        self.main_window.discon_pushButton.clicked.connect(self.disconnect_button)
        self.main_window.setting_save_k_pushButton.clicked.connect(self.save_k_button)
        self.main_window.setting_limit_save_pushButton.clicked.connect(self.save_limit_button)
        self.main_window.setting_limit_config_pushButton.clicked.connect(self.config_limit_button)
        self.main_window.test_start_pushButton.clicked.connect(self.test_start_pushButton)
        self.main_window.test_stop_pushButton.clicked.connect(self.test_stop_pushButton)
        self.main_window.test_save_pushButton.clicked.connect(self.test_save_pushButton)
        self.main_window.test_clear_pushButton.clicked.connect(self.test_clear_pushButton)
        self.main_window.test_up_motor_pushButton.clicked.connect(self.up_motor_button)
        self.main_window.test_down_motor_pushButton.clicked.connect(self.down_motor_button)
        self.main_window.test_in_motor_pushButton.clicked.connect(self.in_motor_button)
        self.main_window.test_out_motor_pushButton.clicked.connect(self.out_motor_button)
        self.main_window.test_stop_motor_pushButton.clicked.connect(self.stop_motor_button)
        self.main_window.test_set_zero_pushButton.clicked.connect(self.set_zero_displacement)

    @Slot()
    @Slot(str)
    @Slot(list)
    @Slot(float)



    def connect_button(self):
        loadcell_x_port, loadcell_y_port, plc_port = self.get_comport_from_test_page()
        self.read_plc_thread.connect_comport_open(plc_port)
        self.read_loadcell_y_thread.connect_comport_open(loadcell_y_port)
        self.read_loadcell_x_thread.connect_comport_open(loadcell_x_port)
        self.read_loadcell_y_thread.start()
        self.read_loadcell_x_thread.start()
        self.read_plc_thread.start()

    def disconnect_button(self):
        self.read_plc_thread.disconnect_comport()
        self.read_loadcell_y_thread.disconnect_comport()
        self.read_loadcell_x_thread.disconnect_comport()
        self.read_loadcell_y_thread.stop()
        self.read_loadcell_x_thread.stop()
        self.read_plc_thread.stop()

    def test_start_pushButton(self):
        self.limit_force_y_for_test = self.main_window.setting_test_force_y_lineEdit.text()
        if self.limit_force_y_for_test == "":
            QMessageBox.warning(self.main_window, "Input Error", "Please enter a value for Force Y before starting the test.")
            return
        elif self.start_thread_mono and self.start_thread_mono.is_alive():
            return 
        else:
            self.loop_mono_state = 1
            self.start_loop_mono_test = True
            self.main_window.resualt_textEdit.clear()   
            self.start_thread_mono = Thread(target=self.run_mootonic_testing, args=())
            self.start_thread_mono.start()

    def test_stop_pushButton(self):
        if self.start_thread_mono and self.start_thread_mono.is_alive():
            self.start_loop_mono_test = False
            self.loop_mono_state = 0
            self.read_plc_thread.stop_motor()

    def run_mootonic_testing(self):
            while self.start_loop_mono_test == True:
                self.setting_force_y = float(self.main_window.setting_test_force_y_lineEdit.text())
                self.force_y_testing = float(self.main_window.test_force_y_lineEdit.text())
                self.force_x_testing = float(self.main_window.test_force_x_lineEdit.text())
                self.dis_y_testing = float(self.main_window.test_dis_y_lineEdit.text())
                self.dis_x_testing = float(self.main_window.test_dis_x_lineEdit.text())
                self.limit_dis_x = float(self.main_window.setting_limit_dis_x_lineEdit.text())
                self.export_data_to_result_textEdit()
                self.delta_dis_y = self.calculate_delta_DY(self.dis_y_testing)
                self.force_y_target = self.calculate_Fy_target(self.force_y_testing,self.delta_dis_y,self.k_setpoint)

                if self.loop_mono_state == 0:
                    pass
                
                elif self.loop_mono_state == 1:
                    self.main_window.resualt_textEdit.append("Time, Force Y, Dis Y, Force X, Dis X")
                    self.allow_export_data = True
                    self.read_plc_thread.down_motor()
                    self.loop_mono_state = 2
                
                elif self.loop_mono_state == 2:
                    if self.force_y_testing >= self.setting_force_y:
                        self.read_plc_thread.stop_motor_y()
                        self.allow_export_data = False
                        time.sleep(1)
                        self.loop_mono_state = 3
                
                elif self.loop_mono_state == 3:
                        # if self.force_y_testing > self.setting_force_y:
                        #     self.read_plc_thread.up_motor()
                        # elif self.force_y_testing < self.setting_force_y:
                        #     self.read_plc_thread.down_motor()
                        if self.wait_time_to_test == 10: #default 60s
                            self.loop_mono_state = 4
                            self.allow_export_data = True
                            self.read_plc_thread.stop_motor_y()
                            self.read_plc_thread.in_motor()
                            self.main_window.resualt_textEdit.append(f"Start shear forward")
                        self.wait_time_to_test += 1
                
                elif self.loop_mono_state == 4:
                    if self.force_y_target > self.force_y_testing:
                            self.read_plc_thread.down_motor()
                            
                    elif self.force_y_target < self.force_y_testing:
                            self.read_plc_thread.up_motor()
                    else:
                        self.read_plc_thread.stop_motor_y()
                        pass
                    if self.dis_x_testing >= self.limit_dis_x:
                        self.main_window.resualt_textEdit.append(f"Start direct shear backward")
                        self.read_plc_thread.out_motor()
                        self.loop_mono_state = 5
                
                elif self.loop_mono_state == 5:
                    if self.force_y_target > self.force_y_testing:
                            self.read_plc_thread.down_motor()
                            
                    elif self.force_y_target < self.force_y_testing:
                            self.read_plc_thread.up_motor()
                    else:
                        self.read_plc_thread.stop_motor_y()
                        pass
                    if self.dis_x_testing <= 0:
                        self.read_plc_thread.stop_motor_x()
                        self.main_window.resualt_textEdit.append(f"test success")
                        self.allow_export_data = False
                        self.loop_mono_state = 6
                        
                elif self.loop_mono_state == 6:
                    pass
                
                elif self.loop_mono_state == 100:
                    self.read_plc_thread.stop_motor()
                print(f"force y target :: {self.force_y_target} , force y now :: {self.force_y_testing} ")
                time.sleep(1)

    def export_data_to_result_textEdit(self):
        if self.allow_export_data == True:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.main_window.resualt_textEdit.append(f"{timestamp}, {self.force_y_testing:.3f}, {self.dis_y_testing:.3f}, {self.force_x_testing:.3f}, {self.dis_x_testing:.3f}")
        else:
            pass

    def calculate_delta_DY(self, dis_y):
        if not hasattr(self, 'prev_dis_y'):
            self.prev_dis_y = None
        try:
            current_dis_y = dis_y
        except ValueError:
            current_dis_y = 0.0
        if self.prev_dis_y is not None:
            self.delta_dis_y = current_dis_y - self.prev_dis_y
        else:
            self.delta_dis_y = 0.0
        self.prev_dis_y = current_dis_y
        
        return self.delta_dis_y

    def calculate_Fy_target(self,Fy_now,delta_dy,k_setpoint):
        target_force = Fy_now + (delta_dy * k_setpoint)
        # print(f" force target == {target_force}")
        return target_force

    def save_k_button(self):
        self.k_setting_success = True
        self.k_setpoint = float(self.main_window.setting_test_K_lineEdit.text())
        

# get comport from test page
    def get_comport_from_test_page(self):
        loadcell_x_port = self.main_window.lx_port_combo.currentText()
        loadcell_y_port = self.main_window.ly_port_combo.currentText()
        plc_port = self.main_window.plc_port_combo.currentText()
        return loadcell_x_port, loadcell_y_port, plc_port

    def port_updated(self, ports):
        # print("Port updated:", ports)
        if ports == ["None"]:
            self.main_window.lx_port_combo.setEnabled(False)
            self.main_window.lx_port_combo.clear()
            self.main_window.lx_port_combo.addItem("None")
            self.main_window.ly_port_combo.setEnabled(False)
            self.main_window.ly_port_combo.clear()
            self.main_window.ly_port_combo.addItem("None")
            self.main_window.plc_port_combo.setEnabled(False)
            self.main_window.plc_port_combo.clear()
            self.main_window.plc_port_combo.addItem("None")
            self.main_window.speed_port_combo.setEnabled(False)
            self.main_window.speed_port_combo.clear()
            self.main_window.speed_port_combo.addItem("None")
        else:
            self.main_window.lx_port_combo.setEnabled(True)
            self.main_window.lx_port_combo.clear()
            self.main_window.ly_port_combo.setEnabled(True)
            self.main_window.ly_port_combo.clear()
            self.main_window.plc_port_combo.setEnabled(True)
            self.main_window.plc_port_combo.clear()
            self.main_window.speed_port_combo.setEnabled(True)
            self.main_window.speed_port_combo.clear()
            for port in ports:
                self.main_window.lx_port_combo.addItem(port.device)
                self.main_window.ly_port_combo.addItem(port.device)
                self.main_window.plc_port_combo.addItem(port.device)
                self.main_window.speed_port_combo.addItem(port.device)

# plc methods and set zero
    def status_port_plc(self, status):
        if status == "true":
            self.plc_status = True
            # print(f"plc status :: {self.plc_status}")
        elif status == "false":
            self.plc_status = False
            # print(f"plc status :: {self.plc_status}")
            
    def set_zero_displacement(self):
        self.zero_dis_x = 0.0
        self.zero_dis_y = 0.0
        self.get_disx_now = self.x_mm
        self.get_disy_now = self.y_mm
        # print(f"get dis x now :: {self.get_disx_now}")
        # print(f"get dis y now :: {self.get_disy_now}")
        self.zero_dis_x = float(self.get_disx_now)
        self.zero_dis_y = float(self.get_disy_now)
        
    def convert_to_mm(self, raw_value):
        final_mm = (raw_value * self.scale) + self.offset
        return final_mm
    
    def update_plc_data(self, data):
        self.dis_x, self.dis_y = data
        if (self.RAW_2 - self.RAW_1) == 0:
            self.scale = 0
        else:
            self.scale = (self.MM_2 - self.MM_1) / (self.RAW_2 - self.RAW_1)
        self.offset = self.MM_1 - (self.RAW_1 * self.scale)
        self.current_raw_x = self.dis_x
        self.current_raw_y = self.dis_y
        self.x_mm = self.convert_to_mm(self.current_raw_x)
        self.y_mm = self.convert_to_mm(self.current_raw_y)
        # print(f"X: {self.current_raw_x} ({self.x_mm:.3f} mm), Y: {self.current_raw_y} ({self.y_mm:.3f} mm)")
        self.dis_x = self.x_mm - self.zero_dis_x
        self.dis_y = self.y_mm - self.zero_dis_y
        self.dis_x = str(round(self.dis_x,3))
        self.dis_y = str(round(self.dis_y,3))
        self.main_window.test_dis_x_lineEdit.setText(self.dis_x)
        self.main_window.test_dis_y_lineEdit.setText(self.dis_y)

# Loadcell Y methods
    def status_port_loadcell_y(self, status):
        if status == "true":
            self.loadcell_y_status = True
            # print(f"loadcell Y status :: {self.loadcell_y_status}")
        elif status == "false":
            self.loadcell_y_status = False
            # print(f"loadcell Y status :: {self.loadcell_y_status}")

    def update_loadcell_y_data(self, data):
        self.loadcell_y = data
        self.area_for_cal = float(self.main_window.setting_limit_area_lineEdit.text())
        self.loadcell_y = round((self.loadcell_y*0.0098)/self.area_for_cal, 2)
        # print(f"Loadcell Y (N/mm²): {self.loadcell_y}")
        self.main_window.test_force_y_lineEdit.setText(str(self.loadcell_y))
        
# Loadcell x methods
    def status_port_loadcell_x(self, status):
        if status == "true":
            self.loadcell_x_status = True
            # print(f"loadcell X status :: {self.loadcell_x_status}")
        elif status == "false":
            self.loadcell_x_status = False
            # print(f"loadcell X status :: {self.loadcell_x_status}")

    def update_loadcell_x_data(self, data):
        self.loadcell_x = data
        self.area_for_cal = float(self.main_window.setting_limit_area_lineEdit.text())
        self.loadcell_x = round((self.loadcell_x*0.0098)/self.area_for_cal, 2)
        self.main_window.test_force_x_lineEdit.setText(str(self.loadcell_x))

# save test data to csv
    def test_save_pushButton(self):
        text = self.main_window.resualt_textEdit.toPlainText()
        if not text.strip():
            print("No data to save.")
            return
        file_path, _ = QFileDialog.getSaveFileName(self.main_window, "Save CSV", "", "CSV Files (*.csv)")
        if not file_path:
            return
        
        lines = text.strip().split('\n')
        rows = [line.split(',') if ',' in line else line.split() for line in lines]

        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerows(rows)

        print(f"Data saved to {file_path}")

# clear test data
    def test_clear_pushButton(self):
        self.main_window.resualt_textEdit.clear()

# motor control methods
    def up_motor_button(self):
        self.read_plc_thread.up_motor()
        # print("up motor")
        
    def down_motor_button(self):
        self.read_plc_thread.down_motor()

    def in_motor_button(self):
        self.read_plc_thread.in_motor()

    def out_motor_button(self):
        self.read_plc_thread.out_motor()

    def stop_motor_button(self):
        self.read_plc_thread.stop_motor()

# =========================== Setting parameter limit methods =============================
    def save_limit_button(self):
        read_limit_wx = self.main_window.setting_limit_force_x_lineEdit.text()
        read_limit_wy = self.main_window.setting_limit_force_y_lineEdit.text()
        read_limit_dx = self.main_window.setting_limit_dis_x_lineEdit.text()
        read_limit_dy = self.main_window.setting_limit_dis_y_lineEdit.text()
        read_area = self.main_window.setting_limit_area_lineEdit.text()
        self.databass_controller.set_parameter_to_setting(read_limit_wx,read_limit_wy,read_limit_dx,read_limit_dy,read_area)
        self.main_window.save_parameter_setting()

    def config_limit_button(self):
        self.main_window.config_parameter_setting()

    def show_parameter(self):
        self.data_st = str(self.databass_controller.read_parameter_to_setting()).strip("[]").strip("()").split(",")
        self.ID_P = str(self.data_st[0])
        self.limit_wx = str(self.data_st[1])
        self.limit_wy = str(self.data_st[2])
        self.limit_dx = str(self.data_st[3])
        self.limit_dy = str(self.data_st[4])
        self.area_test = str(self.data_st[5])
        self.main_window.setting_limit_force_x_lineEdit.setText(self.limit_wx)
        self.main_window.setting_limit_force_y_lineEdit.setText(self.limit_wy)
        self.main_window.setting_limit_dis_x_lineEdit.setText(self.limit_dx)
        self.main_window.setting_limit_dis_y_lineEdit.setText(self.limit_dy)
        self.main_window.setting_limit_area_lineEdit.setText(self.area_test)
        self.main_window.setting_limit_force_x_lineEdit.setEnabled(False)
        self.main_window.setting_limit_force_y_lineEdit.setEnabled(False)
        self.main_window.setting_limit_dis_x_lineEdit.setEnabled(False)
        self.main_window.setting_limit_dis_y_lineEdit.setEnabled(False)
        self.main_window.setting_limit_area_lineEdit.setEnabled(False)
        self.main_window.setting_test_K_lineEdit.setText(str(0))


# End methods
    def Show_main(self):
        self.main_window.Show()
        