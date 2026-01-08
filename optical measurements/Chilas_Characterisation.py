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
read_wavelength = 1550
write_sleep = 0.5
used_directory = 'Chilas_Sweep_Data\\'        #used directory to save the data, has to exist before the code is runned
first_subdir = name_first_subdir()                                  #directory for one full sweep, is unique because the date and time are imported

os.chdir(used_directory)

os.mkdir(first_subdir)
os.chdir(first_subdir)
#print(os.getcwd())
PM.Set_Read_Wavelength(read_wavelength)
OSA.Set_Wavelength_Span(20)
time.sleep(write_sleep)

laser_str = str(TLS.IdentifyChilas())
PM_and_Chilas_info = f'#\n#Powermeter: "'+PM.Identify()+f'"\n#Readwavelength: {read_wavelength}\n#\n#Laser: "'+laser_str+'"\n#'
OSA.Export_OSA_Settings(comment=PM_and_Chilas_info)   #Don't change OSA settings after that comand!!!

start_time = time.time()

for c in range(50,TLS.max_lasercurr,50):                               #TLS.max_lasercurr is 250
    TLS.SetLasCurrLev(c)
    time.sleep(write_sleep)
    sec_subdir = f'Lasercurr_{c}mA\\'
    os.mkdir(sec_subdir)
    os.chdir(sec_subdir)
    for a in TLS.actuator_numbers:
        third_subdir = f'Activ_Actuator_{a}\\'
        os.mkdir(third_subdir)
        os.chdir(third_subdir)
        for rv in range(0, TLS.max_actuatorvoltage,5):                 #TLS.max_actuatorvoltage is 16
            TLS.Set_All_Actuators_without_This(a, rv)
            time.sleep(write_sleep)
            fourth_subdir = f'Rest_Actuators_{rv}V\\'
            os.mkdir(fourth_subdir)
            os.chdir(fourth_subdir)
            for av in range(0, TLS.max_actuatorvoltage, 3):             #TLS.max_actuatorvoltage is 16
                TLS.SetActuatorVoltage(a, av)
                time.sleep(write_sleep)
                filename = f'Activ_Actuator_{av}V.txt'
                OSA.Sweep()
                x, y = OSA.Get_Double_Trace_Data()
                peaks, properties = OSA.Get_Peaks(x, y)
                widths, left, right = wwt.Get_Peak_Widths(x, y, peaks, properties, 3)               #x, y, peaks, properties, 3
                if len(peaks)!= 0:
                    peak_powers = []
                    for i in peaks:
                        peak_powers.append(x[i])
                    peak_power = max(peak_powers)
                    position = peak_powers.index(peak_power)
                    peak_wavelength = x[peaks[position]]
                    number_peaks = len(peaks)
                    SMSR_str = OSA.Get_SMSR()
                    OSNR_str = OSA.Get_OSNR()
                    PM_peak_power = PM.Read_Double_Power()
                    commend = f'#c peak_power  ; peak_wavelength   ; peak_width  ; number_of_peaks; SMSR    ; OSNR  \n#v {PM_peak_power}; {peak_wavelength}; {widths[position]}; {number_peaks}; '+SMSR_str.strip()+'; '+OSNR_str.strip()
                else:
                    commend = '#c peak_power  ; peak_wavelength   ; peak_width  ; number_of_peaks; SMSR    ; OSNR  \n#v -500'

                OSA.Export_Doubled_Trace_File(file_name=filename, comment=commend, folder_address=None)
                position = 0
            os.chdir('..')
        os.chdir('..')
    os.chdir('..')

sweeptime = time.time()-start_time
print(f'Sweep lasted {sweeptime/60}min')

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