# pzvisa and visa issues
# https://stackoverflow.com/questions/53459065/pyvisa-can-not-locate-a-visa-implementation


# import libraries
import pyvisa
import time
import math
import numpy as np

'''
rm = pyvisa.ResourceManager() # create a list of all visa resources attached to the PC
print(rm.list_resources()) # print the list

powerMeterAddr = rm.list_resources()[0]

# PMA = "USB0::0x1313::0x8078::P0030380::INST"

print(powerMeterAddr)

# Open a visa cpnnectioon with the power
PM100D = rm.open_resource(powerMeterAddr) # open the resource


for i in range(0, 3, 1):
    print(PM100D.query("Meas?"))
    time.sleep(1)

print(PM100D.query('CORRection:WAVelength?'))
PM100D.write('CORRection:WAVelength 1550')
print(PM100D.query('CORRection:WAVelength?'))
question = float(PM100D.query('CORRection:WAVelength?')) == 1550
print(question)
print(PM100D.query('*IDN?'))

PM100D.close() # close the resource when it is no longer needed
'''

class VISA_Iface(object):

    def __init__(self, address=None):
        '''
        Set start parameter and open communication
        '''
        try:
            self.MOD_NAME_STR = "PM100D_Lib"
            self.FUNC_NAME = ".VISA_Iface()" # use this in exception handling messages
            self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

            self.Read_Wavelength_max = 1700
            self.Read_Wavelength_min = 800
            self.start_wavelength = 1550
            self.start_unit = 'dBm'

            self.Units = {'W': 0, 'mW': 1, 'dBm': 2}

            self.write_sleep = 0.1
            self.read_sleep = 0

            self.rm = None
            self.res_manag = None
            self.address = address
            self.conection = [False, None]

            if self.address == None:
                self.Find_PM100D()

            self.Open_Comm()
        except TypeError as e:
            print(self.ERR_STATEMENT)
            print(e)
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Open_Comm(self):
        '''
        Open communication with PM100D,

        self address has to be defined
        '''
        self.FUNC_NAME = ".Open_Comm()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME
        
        try: 
            if self.address is not None:
                self.rm = pyvisa.ResourceManager()
                self.res_manag = self.rm.open_resource(self.address)
                self.conection = [True, self.address]
                print('PM100D connected successfully')
                self.Set_Read_Wavelength(self.start_wavelength)
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n self.address must be defined'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Find_PM100D(self):
        '''
        Lists all VISA devices that are available queryes the *IDN? and sets the address if it finds 'P0030380' 
        '''
        self.FUNC_NAME = ".Find_PM100D()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME
        
        try: 
            rm = pyvisa.ResourceManager()
            addresses = rm.list_resources()
            #print(addresses)
            if len(addresses) > 0:
                for address in addresses:
                    if 'P0030380' in address:
                        self.address = address
                        print('found PM100D as ' + address)
                        break
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no visa device found'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def IdentyPM100D(self):
        '''
        Querys the *IDN? string and prints the answer
        '''
        self.FUNC_NAME = ".IdentyPM100D()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.conection[0]:
                identity = self.res_manag.query('*IDN?')
                print('Identity of PM100D is: '+identity)
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)


    def Identify(self):
        '''
        Querys the *IDN? string and returns the answer
        '''
        self.FUNC_NAME = ".Identify()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.conection[0]:
                identity = self.res_manag.query('*IDN?')
                return identity
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)


    def Close(self):
        '''
        Closes the communication with the PM100D
        '''
        self.FUNC_NAME = ".Close()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.conection[0]:
                self.rm.close()
                self.conection = [False, None]
                print('Conection to PM100D closed')
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no PM100D conected'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Set_Read_Wavelength(self, wavelength_nm):
        '''
        Sets the read wavelength to the given value if it's not allready there,

        wavelength  must be given in nm and must be between 800 and 1700
        '''
        self.FUNC_NAME = ".Set_Read_Wavelength()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME
        
        try:
            c1 = self.conection[0]
            c2 = True if wavelength_nm <= self.Read_Wavelength_max and wavelength_nm >= self.Read_Wavelength_min else False
            c10 = c1 and c2

            if c10:
                if float(self.res_manag.query('CORRection:WAVelength?')) == wavelength_nm:
                    print(f'wavelength is {wavelength_nm} nm')
                else:
                    self.res_manag.write(f'CORRection:WAVelength {wavelength_nm}')
                    time.sleep(self.write_sleep)
                    print(f'wavelength set to {wavelength_nm} nm')
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\n wavelength must be in the range of {self.Read_Wavelength_min}-{self.Read_Wavelength_max} nm'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Read_Power(self, unit='dBm', wavelength_nm=None):
        '''
        Reads power at the before set or given wavelength and then calculates the result to the given unit,

        valid units are 'W', 'mW' and 'dBm'
        wavelength  must be given in nm and must be between 800 and 1700
        '''
        self.FUNC_NAME = ".Read_Power()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.conection[0]
            c2 = True if unit in self.Units else False
            c3 = True if wavelength_nm == None or (wavelength_nm <= self.Read_Wavelength_max and wavelength_nm >= self.Read_Wavelength_min) else False
            c10 = c1 and c2 and c3

            if c10:
                if isinstance(wavelength_nm, float or int):
                    self.Set_Read_Wavelength(wavelength_nm)
                result = float(self.res_manag.query('MEAS?'))
                results = [result, result*1000, 10 * math.log10(result) + 30]
                time.sleep(self.read_sleep)
                return results[self.Units[unit]]
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\n unit must be in {self.Units.keys()}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n wavelength must be None or a number between 800 and 1700'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Read_Double_Power(self, unit='dBm', wavelength_nm=None):
        '''
        Reads power at the before set or given wavelength, doubles it and then calculates the result to the given unit,

        valid units are 'W', 'mW' and 'dBm'
        wavelength  must be given in nm and must be between 800 and 1700
        '''
        self.FUNC_NAME = ".Read_Double_Power()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.conection[0]
            c2 = True if unit in self.Units else False
            c3 = True if wavelength_nm == None or (wavelength_nm <= self.Read_Wavelength_max and wavelength_nm >= self.Read_Wavelength_min) else False
            c10 = c1 and c2 and c3

            if c10:
                if isinstance(wavelength_nm, float or int):
                    self.Set_Read_Wavelength(wavelength_nm)
                result = float(self.res_manag.query('MEAS?'))*2
                time.sleep(self.read_sleep)
                results = [result, result*1000, 10 * math.log10(result) + 30]
                return results[self.Units[unit]]
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\n unit must be in {self.Units.keys()}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n wavelength must be None or a number between 800 and 1700'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Read_MultiPower(self, unit='dBm', no_reads=11, wavelength_nm=None):
        '''
        Reads the power multiple times and returns all results in the given unit,
        
        valid units are 'W', 'mW' and 'dBm'
        wavelength  must be given in nm and must be between 800 and 1700
        no_reads must be bigger then 2 and smaller then 500
        '''
        self.FUNC_NAME = ".Read_MultiPower()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.conection[0]
            c2 = True if unit in self.Units else False
            c3 = True if wavelength_nm == None or (wavelength_nm <= self.Read_Wavelength_max and wavelength_nm >= self.Read_Wavelength_min) else False
            c4 = True if no_reads > 2 and no_reads < 500 else False
            c10 = c1 and c2 and c3 and c4

            if c10:
                if isinstance(wavelength_nm, int):
                    self.Set_Read_Wavelength(wavelength_nm)
                results = np.array([])
                for i in range(1,no_reads+1):
                    results = np.append(results, self.Read_Power(unit))
                return results
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\n unit must be in {self.Units.keys()}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n wavelength must be None or a number between 800 and 1700'
                if not c4:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no_reads must be a number between 2 and 500'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Read_AveragePower(self, unit='dBm', no_reads=11, wavelength_nm=None):
        '''
        Reads the power multiple times and returns the average in the given unit,
         
        valid units are 'W', 'mW' and 'dBm'
        wavelength  must be given in nm and must be between 800 and 1700
        no_reads must be bigger then 2 and smaller then 500
        '''
        self.FUNC_NAME = ".Read_AveragePower()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.conection[0]
            c2 = True if unit in self.Units else False
            c3 = True if wavelength_nm == None or (wavelength_nm <= self.Read_Wavelength_max and wavelength_nm >= self.Read_Wavelength_min) else False
            c4 = True if no_reads > 2 and no_reads < 500 else False
            c10 = c1 and c2 and c3 and c4

            if c10:
                if isinstance(wavelength_nm, int):
                    self.Set_Read_Wavelength(wavelength_nm)
                results = self.Read_MultiPower(unit, no_reads)
                sum_res = 0
                for i in results:
                    sum_res += i
                result = sum_res / len(results)
                return result
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\n unit must be in {self.Units.keys()}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n wavelength must be None or a number between 800 and 1700'
                if not c4:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no_reads must be a number between 2 and 500'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)


    def Powermeter_Mode(self):
        '''
        Holdes the communication open while waiting for instructions,
        
        it's a textbased interface'''
        self.FUNC_NAME = ".Powermeter_Mode()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.conection[0]:
                do = True
                read_unit = self.start_unit
                while do:
                    action = int(input(self.Powermeter_Promt()))
                    if action == -1:
                        print('\nEnd Program\n')
                        do = False
                    elif action == 1:
                        self.IdentyPM100D()
                        continue
                    elif action == 2:
                        self.Set_Wavelength_Promt()
                        continue
                    elif action == 3:
                        self.Read_Single_Value_Promt(read_unit)
                        continue
                    elif action == 4:
                        self.Read_Average_Value_Promt(read_unit)
                        continue
                    elif action == 5:
                        read_unit = input('Enter one of these units W, mW or dBm: ')
                        print('Read unit set to '+read_unit)
                        continue
                    else:
                        print('Input Value not recognised')
                        continue
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\n no conection to PM100D'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)


    def Powermeter_Promt(self):
        '''
        This creates the main promt 
        '''
        start = '\nOptions for PM100D Powermeter Mode:\n'
        message = '\nInput Value to Indicate Option You Require: '
        newline = '\n'

        option1 = 'Identify Device'
        option2 = 'Set Wavelength'
        option3 = 'Read Single Value'
        option4 = 'Read Average Value'
        option5 = 'Set Read Unit'
        option6 = 'End Powermeter Mode'

        theOptions = [option1, option2, option3, option4, option5, option6]
    
        theValues = ['1', '2', '3', '4', '5', '-1']
    
        width = max(len(item) for item in theOptions) + 5

        prompt = start
        for i in range(0, len(theOptions), 1):
            prompt = prompt + theOptions[i].ljust(width) + theValues[i] + newline
        prompt = prompt + message
        
        return prompt
    

    def Set_Wavelength_Promt(self):

        wavelength = float(input('Enter wavelength in nm: '))
        self.Set_Read_Wavelength(wavelength)


    def Read_Single_Value_Promt(self, unit):

        result = self.Read_Power(unit)
        print(f'Power is {result}'+unit)


    def Read_Average_Value_Promt(self, unit):

        result = self.Read_AveragePower(unit)
        print(f'Averagepower is {result}'+unit)


#PM100D = VISA_Iface()

#PM100D.IdentyPM100D()

#PM100D.Powermeter_Mode()

#PM100D.Close()
'''
 def Read_Power(self):

        self.FUNC_NAME = ".Read_Power()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:

        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
'''