# Import various modules

import os
import pandas
import sys
import glob
import re
import serial
import pyvisa
import time
import numpy
import math
import Chilas_Lib
import OSA_AQ6370D_time_Lib
from datetime import datetime
import matplotlib.pyplot as plt
import Work_With_Exported_Trace_Lib

# The aim of this script is to establish comms with the Chilas TLS
# R. Sheehan 13 - 11 - 2025

MOD_NAME_STR = "Chilas_Ctrl"

def Chils_Ctrl_Hacking():
    # Script for hacking through comms issues related to the Chilas TLS
    # FHP has already solved the major issues when he attempted to setup comms in LabVIEW
    # use the lessons learned here
    # R. Sheehan 13 - 11 - 2025
    
    FUNC_NAME = ".Chils_Ctrl_Hacking()" # use this in exception handling messages
    ERR_STATEMENT = "Error: " + MOD_NAME_STR + FUNC_NAME
    
    try:
        # start by attempting to set up a serial connection between the PC and the Chilas TLS
        
        # parameters to be passed to the serial open command
        ChilasPort = 'COM3' # this will have to be checked on your computer
        baudRate = 57600 # serial comms baud_rate
        readTimeout = 3 # timeout for reading data from the Chilas TLS, units of second
        writeTimeout = 0.5 # timeout for writing data to the Chilas TLS, units of second
        instr_obj = None # assign a default argument to the instrument object
        
        instr_obj = serial.Serial(port = ChilasPort, baudrate = baudRate, timeout = readTimeout, write_timeout = writeTimeout, stopbits = serial.STOPBITS_ONE, parity = serial.PARITY_NONE)
        
        # serial returns a boolean that can be used to test if the comms channel is open or not
        if instr_obj:
            # comms channel is open proceed

            # Both the following commands must execute successfully

            # Check that the comms link was established correctly
            instr_obj.write(b'CMDL?\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
            response = instr_obj.read_until('\n',size=None) # what should the response be? 
            print('\n',response)
            # response in this case should be b'0 CMDL?,DRV:,LSR:,TEC:,*RST,*IDN?,SYST:,COMM:\r\n'
        
            # Check that the comms link was established correctly
            instr_obj.write(b'*IDN?\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
            response = instr_obj.read_until('\n',size=None) # what should the response be? 
            print('\n',response)
            # response in this case should be b'0 Chilas BV,XMod Laser Controller v242,0012022190046,1.64\r\n'
        
            PLAY_WITH_LASER = False

            if PLAY_WITH_LASER:
                # Switch on the laser system Using the following command
                instr_obj.write(b'SYST:STAT 1\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'
        
                # Once this command executes successfully, switch the laser on
                instr_obj.write(b'LSR:STAT 1\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'
        
                # Set the laser current level
                instr_obj.write(b'LSR:ILEV 75.6\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'
        
                # Set the uHeater voltage to change its phase
                instr_obj.write(b'DRV:D 0 3.5\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'
            
                # Set the uHeater voltage to change its phase
                instr_obj.write(b'DRV:D 0 0.0\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'
            
                # Set the laser current level
                instr_obj.write(b'LSR:ILEV 0.0\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be? 
                #print('\n',response)
                # response b'0\r\n'

                # Switch the laser off
                instr_obj.write(b'LSR:STAT 0\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                response = instr_obj.read_until('\n',size=None) # what should the response be?
                print('\n',response)
                # response b'0\r\n'
        
                # Swtich the system off
                instr_obj.write(b'SYST:STAT 0\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                #response = instr_obj.read_until('\n',size=None) # what should the response be?
                #print('\n',response)
                # response b'0\r\n'

            # close the channel when it is no longer needed
            instr_obj.close()
        else:
            print('Could not open port:',ChilasPort)
            raise serial.SerialException
    except serial.SerialException as e:
        print(ERR_STATEMENT)
        print(e)        

def Chilas_Class_Hacking():

    # Use this to test the object methods

    TLS = Chilas_Lib.Chilas_Iface(port_name='COM3')
    OSA = OSA_AQ6370D_time_Lib.VISA_Iface()
    
    #TLS.SetLasCurrLev(200)
    #time.sleep(1)
    #OSA.Sweep()
    
    #'''
    write_sleep = 0.5
    used_directory = 'Chilas_Sweep_Data\\'        #used directory to save the data, has to exist before the code is runned
    first_subdir = name_first_subdir()                                  #directory for one full sweep, is unique because the date and time are imported

    os.chdir(used_directory)

    os.mkdir(first_subdir)
    os.chdir(first_subdir)
    #print(os.getcwd())
    OSA.Set_Wavelength_Span(20)
    TLS.SetLasCurrLev(200)
    time.sleep(write_sleep)
    for a in TLS.actuator_numbers:
        third_subdir = f'Activ_Actuator_{a}\\'
        os.mkdir(third_subdir)
        os.chdir(third_subdir)
        for rv in range(0, TLS.max_actuatorvoltage,4):
            TLS.Set_All_Actuators_without_This(a, rv)
            for av in range(0, TLS.max_actuatorvoltage, 4):
                TLS.SetActuatorVoltage(a, av)
                time.sleep(1)
                OSA.Sweep()
                x, y = OSA.Get_Trace_Data('A')
                peaks = OSA.Get_Peaks(x, y)
                plt.figure()
                plt.plot(x, y, label="raw")
                plt.plot(x[peaks], y[peaks], "xr", label="peaks")

                plt.legend()
                plt.show()
                time.sleep(1)
    #'''
    
    TLS.Close()
    OSA.Close()

def Work_with_export_Hacking():

    FUNC_NAME = ".Work_with_export_Hacking()" # use this in exception handling messages
    ERR_STATEMENT = "Error: " + MOD_NAME_STR + FUNC_NAME
    
    wwt = Work_With_Exported_Trace_Lib.txt_File()
    copied_path = r'C:\Users\ja_he\OneDrive - Hochschule Coburg\Praxissemester-Jakobs_Laptop\UCC-Internship\Chilas_Sweep_Data\Chilas_TLS_26.01.2026_19.08'
    folder_path = str(copied_path)
    wwt.Collect_Characterisation_Data(folder_path=folder_path)

def Plot_over_Actuator(activ_actuator):

    FUNC_NAME = ".Plot_over_Actuator()" # use this in exception handling messages
    ERR_STATEMENT = "Error: " + MOD_NAME_STR + FUNC_NAME

    try:
        if activ_actuator in [0, 1, 2, 3, 4, 5]:
            if activ_actuator == 0:
                rest_actuator = 1
            else:
                rest_actuator = 0
            filename = 'Summarised_Data.csv'
            copied_path = r'C:\Users\ja_he\OneDrive - Hochschule Coburg\Praxissemester-Jakobs_Laptop\UCC-Internship\Chilas_Sweep_Data\Chilas_TLS_26.01.2026_19.08'
            folder_path = str(copied_path)
            os.chdir(folder_path)
            experiment = pandas.read_csv(filename, comment='#', sep=';', na_values=' ', skip_blank_lines=True)

            print(list(experiment))

            selected_actuator = experiment[experiment['activ_actuator_number'] == activ_actuator]

            #print(actuator0)

            inactiv_values = numpy.sort(selected_actuator[f'Actuator_{rest_actuator}_V'].unique().tolist())
            #print(list(inactiv_values))
            if len(inactiv_values) > 10:
                second_rest = inactiv_values[::3]
                #print(second_rest)
                actuator = selected_actuator[selected_actuator[f'Actuator_{rest_actuator}_V'].isin(second_rest)]
                #print(actuator)
            else:
                actuator = selected_actuator
            #'''
            I_las_activ = actuator[actuator['I_las_mA'] == 150]

            rest_Voltage = I_las_activ[f'Actuator_{rest_actuator}_V']
            activ_Voltage = I_las_activ[f'Actuator_{activ_actuator}_V']
            peak_powers = I_las_activ['peak_power']
            peak_wavelength = I_las_activ['peak_wavelength']
            peak_widths = I_las_activ['peak_width']
            number_of_peaks = I_las_activ['number_of_peaks']
            smsr = I_las_activ['SMSR'].str.rsplit(",", n=1).str[-1].astype(float)
            
            #print(I_las_activ_0)

            #rest_actuators_at_150mA = I_las_activ_0[I_las_activ_0['Actuator_1_V'] == 12]

            #print(rest_actuators_at_150mA)

            plt.scatter(x=activ_Voltage, y=smsr, c=rest_Voltage, cmap='tab20')

            c_bar = plt.colorbar()
            c_bar.set_label('Voltage of the non activ Actuators in V')

            #plt.xscale('log')
            #plt.yscale('log')

            plt.title(f'actuator {activ_actuator} at 150mA laser current')
            plt.xlabel('Voltage of the activ Actuator in V')
            plt.ylabel('smsr in dBm')

            plt.show()
            #'''
        else:
            ERR_STATEMENT += '\nactiv_actuator must be in [0, 1, 2, 3, 4, 5]'
            raise Exception
        
    except Exception as e:
        print(ERR_STATEMENT)
        print(e)
        
def Plot_over_las_curr(actuator_voltage):

    FUNC_NAME = ".Plot_over_las_curr()" # use this in exception handling messages
    ERR_STATEMENT = "Error: " + MOD_NAME_STR + FUNC_NAME

    try:
        activ_actuators = [0, 1, 2, 3, 4, 5]
        filename = 'Summarised_Data.csv'
        copied_path = r'C:\Users\ja_he\OneDrive - Hochschule Coburg\Praxissemester-Jakobs_Laptop\UCC-Internship\Chilas_Sweep_Data\Chilas_TLS_26.01.2026_19.08'
        folder_path = str(copied_path)
        os.chdir(folder_path)
        experiment = pandas.read_csv(filename, comment='#', sep=';', na_values=' ', skip_blank_lines=True)

        print(list(experiment))
        
        for activ in activ_actuators:
            if activ == 0:
                selected_actuator = experiment[experiment[f'Actuator_{activ}_V'] == actuator_voltage]
            else:
                las_curr_data  = selected_actuator[selected_actuator[f'Actuator_{activ}_V'] == actuator_voltage]
                selected_actuator = las_curr_data
            

        #print(actuator0)

        
        #'''
        las_curr = las_curr_data['I_las_mA']

        peak_powers = las_curr_data['peak_power']
        peak_wavelength = las_curr_data['peak_wavelength']
        peak_widths = las_curr_data['peak_width']
        number_of_peaks = las_curr_data['number_of_peaks']

        activ_actuator = las_curr_data['activ_actuator_number']    
        #print(I_las_activ_0)

        #rest_actuators_at_150mA = I_las_activ_0[I_las_activ_0['Actuator_1_V'] == 12]

        #print(rest_actuators_at_150mA)

        plt.scatter(x=las_curr, y=peak_powers, c=activ_actuator, cmap='Set1')

        c_bar = plt.colorbar()
        c_bar.set_label('Voltage of the non activ Actuators in V')

        #plt.xscale('log')
        #plt.yscale('log')

        plt.title(f'all actuators at {actuator_voltage}V')
        plt.xlabel('laser current in mA')
        plt.ylabel('peak power in dBm')

        plt.show()
        #'''
    except Exception as e:
        print(ERR_STATEMENT)
        print(e)

def name_first_subdir():
    '''
    creates the str for the dir in Chilas_Sweep_Data in the firmat "Chilas_TLS_DD.MM.JJJJ_hh:mm\\"
    '''
    now = datetime.now()
    return f'Chilas_TLS_{now:%d.%m.%Y_%H.%M}\\'

def main():
    pass
#'''
if __name__ == '__main__':
    main()

    pwd = os.getcwd() # get current working directory

    print(pwd)
    
    #Chils_Ctrl_Hacking()

    #Chilas_Class_Hacking()

    #Work_with_export_Hacking()

    Plot_over_Actuator(5)

    #Plot_over_las_curr(14)
#'''

