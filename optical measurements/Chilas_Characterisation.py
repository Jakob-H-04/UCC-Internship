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


laser_curr_start = 50           #Start laser current in mA must be in [0, 250]                      max laser current is 250mA
laser_curr_step = 50           #Laser current stepsize in mA must be bigger than 0 

rest_actuator_volt_start = 0    #Rest actuator voltage start in V must be in [0, 16]                max actuator voltage is 16V
rest_actuator_volt_step = 1     #Rest actuator voltage stepsize in V must be bigger than 0

activ_actuator_volt_start = 0   #Activ actuator voltage start in V must be in [1, 16]               max actuator voltage is 16V
activ_actuator_volt_step = 1    #Activ actuator voltage stepsize in V must be bigger than o

FUNC_NAME = ".Chilas_Characterisation()" # use this in exception handling messages
ERR_STATEMENT = "Error: " + FUNC_NAME
try:
    c1 = True if laser_curr_start>=0 and laser_curr_start<=250 else False

    c10 = c1

    if c10:
        OSA = OSA_AQ6370D_time_Lib.VISA_Iface()
        TLS = Chilas_Lib.Chilas_Iface()
        PM = PM100D_Lib.VISA_Iface()
        wwt = Work_With_Exported_Trace_Lib.txt_File()


        #'''
        #Chilas_Sweep_Data_Address = 'C:/Users/ja_he/OneDrive - Hochschule Coburg/Praxissemester-Jakobs_Laptop/UCC-Internship/optical measurements/Chilas_Sweep_Data'
        read_wavelength = 1550
        write_sleep = 0.5
        used_directory = 'Chilas_Sweep_Data\\'                              #used directory to save the data, has to exist before the code is runned
        first_subdir = name_first_subdir()                                  #directory for one full sweep, is unique because the date and time are imported

        c = laser_curr_start
        rv = rest_actuator_volt_start
        av = activ_actuator_volt_start

        os.chdir(used_directory)

        os.mkdir(first_subdir)
        os.chdir(first_subdir)
        #print(os.getcwd())
        PM.Set_Read_Wavelength(read_wavelength)
        OSA.Set_Wavelength_Span(20)
        time.sleep(write_sleep)

        laser_str = str(TLS.IdentifyChilas())
        PM_and_Chilas_info = '#\n#Powermeter: '+PM.Identify()+f'\n#Readwavelength: {read_wavelength}\n#\n#Laser: '+laser_str.strip()+'#'
        OSA.Export_OSA_Settings(comment=PM_and_Chilas_info)   #Don't change OSA settings after that comand!!!

        start_time = time.time()

        while c <= TLS.max_lasercurr:                               #TLS.max_lasercurr is 250
            TLS.SetLasCurrLev(c)
            time.sleep(write_sleep)
            sec_subdir = f'Lasercurr_{c}mA\\'
            os.mkdir(sec_subdir)
            os.chdir(sec_subdir)
            for a in TLS.actuator_numbers:
                third_subdir = f'Activ_Actuator_{a}\\'
                os.mkdir(third_subdir)
                os.chdir(third_subdir)
                while rv <= TLS.max_actuatorvoltage:                 #TLS.max_actuatorvoltage is 16
                    TLS.Set_All_Actuators_without_This(a, rv)
                    time.sleep(write_sleep)
                    fourth_subdir = f'Rest_Actuators_{rv}V\\'
                    os.mkdir(fourth_subdir)
                    os.chdir(fourth_subdir)
                    while av <= TLS.max_actuatorvoltage:             #TLS.max_actuatorvoltage is 16
                        TLS.SetActuatorVoltage(a, av)
                        time.sleep(write_sleep)
                        filename = f'Activ_Actuator_{av}V.txt'
                        OSA.Sweep()
                        x, y = OSA.Get_Double_Trace_Data()
                        peaks, properties = OSA.Get_Peaks(x, y)
                        widths, left, right = wwt.Get_Peak_Widths(x, y, peaks, properties, 3)               #x, y, peaks, properties, 3
                        PM_power = PM.Read_Double_Power()
                        if len(peaks)!= 0:
                            peak_powers = []
                            for i in peaks:
                                peak_powers.append(y[i])
                            peak_power = max(peak_powers)
                            position = peak_powers.index(peak_power)
                            peak_wavelength = x[peaks[position]]
                            number_peaks = len(peaks)
                            SMSR_str = OSA.Get_SMSR()
                            OSNR_str = OSA.Get_OSNR()
                            
                            commend = f'#cpeak_power;peak_wavelength;peak_width;number_of_peaks;total_power;SMSR;OSNR\n#v{peak_power};{peak_wavelength};{widths[position]};{number_peaks};{PM_power};'+SMSR_str.strip()+';'+OSNR_str.strip()
                        else:
                            commend = f'#cpeak_power;peak_wavelength;peak_width;number_of_peaks;total_power;SMSR;OSNR\n#v ; ; ;0;{PM_power}; ; '

                        OSA.Export_Doubled_Trace_File(file_name=filename, comment=commend, folder_address=None)
                        av += activ_actuator_volt_step
                    rv += rest_actuator_volt_step
                    av = activ_actuator_volt_start
                    os.chdir('..')
                rv = rest_actuator_volt_start
                os.chdir('..')
            c += laser_curr_step
            os.chdir('..')

        sweeptime = time.time()-start_time
        print(f'Sweep lasted {sweeptime/60}min')

        #'''
        #plot = Plot_Exported_Trace.Plot_Export_Trace()
        #plot.Plot_Exported_Trace(file_name='all_actuators_on_value_0')

        #OSA.Plot_Trace()

        OSA.Close()
        TLS.Close()
    else:
        if not c1:
            ERR_STATEMENT += '\nlaser_curr_start must be in [0, 250]'
        
        raise Exception
except Exception as e:
    print(ERR_STATEMENT)
    print(e)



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