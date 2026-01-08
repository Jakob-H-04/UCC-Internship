'''
This program is bild to measure optical spectra and sweep through actuators 
'''
import OSA_AQ6370D_time_Lib
import Chilas_Lib
import PM100D_Lib
import time
import Work_With_Exported_Trace_Lib 
import os
from datetime import datetime

def name_first_subdir():
    '''
    creates the str for the dir in Chilas_Sweep_Data in the firmat "Chilas_TLS_DD.MM.JJJJ_hh:mm\\"
    '''
    now = datetime.now()
    return f'Chilas_TLS_{now:%d.%m.%Y_%H.%M}\\'

OSA = OSA_AQ6370D_time_Lib.VISA_Iface()
TLS = Chilas_Lib.Chilas_Iface()
PM = PM100D_Lib.VISA_Iface()
wwt = Work_With_Exported_Trace_Lib.txt_File()


#'''
#Chilas_Sweep_Data_Address = 'C:/Users/ja_he/OneDrive - Hochschule Coburg/Praxissemester-Jakobs_Laptop/UCC-Internship/optical measurements/Chilas_Sweep_Data'

write_sleep = 0.5
used_directory = 'optical measurements\\Chilas_Sweep_Data\\'        #used directory to save the data, has to exist before the code is runned
first_subdir = name_first_subdir()                                  #directory for one full sweep, is unique because the date and time are imported

os.chdir(used_directory)

os.mkdir(first_subdir)
os.chdir(first_subdir)
#print(os.getcwd())
OSA.Set_Wavelength_Span(20)
time.sleep(write_sleep)
OSA.Export_OSA_Settings()   #Don't change OSA settings after that comand!!!

for c in range(50,TLS.max_lasercurr,50):
    TLS.SetLasCurrLev(c)
    time.sleep(write_sleep)
    sec_subdir = f'Lasercurr_{c}mA\\'
    os.mkdir(sec_subdir)
    os.chdir(sec_subdir)
    for a in TLS.actuator_numbers:
        third_subdir = f'Activ_Actuator_{a}\\'
        os.mkdir(third_subdir)
        os.chdir(third_subdir)
        for rv in range(0, TLS.max_actuatorvoltage,4):
            TLS.Set_All_Actuators_without_This(a, rv)
            time.sleep(write_sleep)
            for av in range(0, TLS.max_actuatorvoltage, 3):
                TLS.SetActuatorVoltage(a, av)
                time.sleep(write_sleep)
                filename = f'rest_actuators_{rv}V_activ_actuator_{av}.txt'
                OSA.Sweep()
                x, y = OSA.Get_Double_Trace_Data()
                peaks, properties = OSA.Get_Peaks(x, y)
                SMSR_str = OSA.Get_SMSR()
                OSNR_str = OSA.Get_OSNR()
                widths, left, right = wwt.Get_Peak_Widths(x, y, peaks, properties,3)
                commend = f'c peaks  ; peak_widhs   ; SMSR    ; OSNR  \n# {peaks}; {widths}; '+SMSR_str+'; '+OSNR_str
                OSA.Export_Doubled_Trace_File(file_name=filename, comment=commend, folder_address=None)
        os.chdir('..')
    os.chdir('..')



#'''
#plot = Plot_Exported_Trace.Plot_Export_Trace()
#plot.Plot_Exported_Trace(file_name='all_actuators_on_value_0')

#OSA.Plot_Trace()

OSA.Close()
TLS.Close()




'''
write_sleep = 0.5
rest_voltages = [0, 4, 8, 12]

OSA.Set_Wavelength_Center(1550)
OSA.Set_Wavelength_Span(20)

TLS.SetLasCurrLev(100)
time.sleep(write_sleep)
OSA.Sweep()
OSA.Export_Trace_File(comment='all actuators on value 0', file_name='all_actuators_on_value_0')
OSA.Plot_Exported_Trace(file_name='all_actuators_on_value_0')
time.sleep(write_sleep)

for actuator in TLS.actuator_numbers:
    filename = f'actuator_{actuator}_on_value_10'
    info = f'actuator {actuator} on value 10'
    TLS.SetActuatorVoltage(actuator, actuator_voltage=10)
    time.sleep(write_sleep)
    OSA.Sweep()
    OSA.Export_Trace_File(comment=info, file_name=filename)
    OSA.Plot_Exported_Trace(file_name=filename)
    TLS.instr_obj.write(b'DRV:CLR\r\n') #zero all actuators
    TLS.instr_obj.read_until(b'\r\n')
    time.sleep(write_sleep)
#'''