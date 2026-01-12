'''
Implementation of a class for interfacing to the Chilas TLS

R. Sheehan 13 - 11 - 2025
'''


# The laser in UCC is the Chilas-CT3
# More info on specs etc can be found here
# https://photonics.laser2000.co.uk/products/light-sources-safety/lasers/laser-diodes/ultra-narrow-linewidth-lasers/
'''
If the laser isn't working, check powersupply, comunication to the device, if system status is on , if laser status is on and if laser current is set
'''
import os
import sys
import glob
import re
import serial
import time
import numpy


# define the class for interfacing to the Chilas TLS
class Chilas_Iface(object):
    '''
    class for interfacing to the Chilas TLS
    '''
    
    # define the class constructor
    def __init__(self, port_name = None):
        '''
        constructor for the Chilas TLS class
        
        port_name is the name of the COM port to which the Chilas TLS is attached
        port_name = None => PC will search for 1st available Chilas TLS
        '''
        
        try:
            self.MOD_NAME_STR = "Chilas_Lib"
            self.FUNC_NAME = ".Chilas_Iface()" # use this in exception handling messages
            self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

            # parameters to be passed to the serial open command
            self.baud_rate = 57600 # serial comms baud_rate
            self.read_timeout = 3 # timeout for reading data from the Chilas, units of second
            self.write_timeout = 0.5 # timeout for writing data to the Chilas, units of second
            self.ChilasPort = port_name
            self.instr_obj = None # assign a default argument to the instrument object

            self.max_lasercurr = 250
            self.max_actuatorvoltage = 16
            self.actuator_numbers = [0, 1, 2, 3, 4, 5]

            # identify the port name
            if self.ChilasPort is None:
                self.FindChilas() # find the Chilas port attached to the PC
                
            # open the serial comms link to port_name
            self.OpenComms()

        except TypeError as e:
            print(self.ERR_STATEMENT)
            print(e)
        except serial.SerialException as e:
            print(self.ERR_STATEMENT)
            print(e)
            
    # destructor  
    # https://www.geeksforgeeks.org/destructors-in-python/          
    '''
    def __del__(self):
        """
        close the link to the instrument object when it goes out of scope
        """
        
        if self.ChilasPort is not None and self.instr_obj.isOpen():
            # close the link to the instrument object when it goes out of scope
            print('Closing Serial link with:',self.instr_obj.name)
            self.ZeroChilas()
            self.instr_obj.close()
        else:
            # Do nothing, no link to Chilas laser established
            pass
    #'''       
    def __str__(self):
        """
        return a string the describes the class
        """
        
        return "class for interfacing to Chilas TLS"
    
    def CommsStatus(self):
        """
        investigate the status of the serial comms link
        """
        
        if self.ChilasPort is not None and self.instr_obj.is_open:
            print('Communication with:',self.instr_obj.name,' is open')
            return True
        else:
            print('Communication with: Chilas TLS is not open')
            return False

    def OpenComms(self):
        """
        open a serial link to a COM port attached to a Chilas TLS
        """
        
        self.FUNC_NAME = ".OpenComms()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.ChilasPort is not None:
                # open a serial link to a device
                self.instr_obj = serial.Serial(self.ChilasPort, self.baud_rate, timeout = self.read_timeout, write_timeout = self.write_timeout, stopbits=serial.STOPBITS_ONE, parity = serial.PARITY_NONE)
                
                if self.instr_obj:
                    # Specify the reading mode for the Chilas     

                    # Check that the comms link was established correctly
                    self.instr_obj.write(b'CMDL?\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                    response = self.instr_obj.read_until(b'\n',size=None) # what should the response be? 
                    #print('\n',response)
                    # response in this case should be b'0 CMDL?,DRV:,LSR:,TEC:,*RST,*IDN?,SYST:,COMM:\r\n'
                
                    # Check that the comms link was established correctly
                    self.instr_obj.write(b'*IDN?\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                    response = self.instr_obj.read_until(b'\n',size=None) # what should the response be? 
                    #print('\n',response)
                    # response in this case should be b'0 Chilas BV,XMod Laser Controller v242,0012022190046,1.64\r\n'       

                    # TYest to see if response contains S/N: 0012022190046
                    # If it does you can be sure that comms is open
                    # proceed to switch on the laser system
                    snum = b'0012022190046'
                    if snum in response:
                        # comms is confirmed, switch the laser system on
                        self.instr_obj.write(b'SYST:STAT 1\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                        self.instr_obj.read_until(b'\n', size=None)
                        self.ZeroChilas()
                        self.instr_obj.write(b'LSR:STAT 1\r\n') # commands sent to the Chilas TLS must end with CR+LF = '\r\n'
                        self.instr_obj.read_until(b'\n', size=None)

                        print('\nChilas TLS is communicating with PC')
                        print('Laser system is on\n')
                    #self.instr_obj.write(b'SYST:STAT 1\r\n')
                    #time.sleep(0.1)
                    #print(self.instr_obj.read_until(b'\n', size=None))
                    #self.ZeroChilas()
                    #self.CommsStatus()
                else:
                    # serial comms is not open, throw an error
                    print('Could not open port:',self.ChilasPort)
                    raise serial.SerialException
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\nNo Chilas attached to PC'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
    
    def ZeroChilas(self):
        '''
        zeroes all actuators, sets the laser current to 0 and turns of the laser
        '''
        self.FUNC_NAME = ".ZeroChilas()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.instr_obj.is_open:
                self.instr_obj.write(b'DRV:CLR\r\n') #zero all actuators
                self.instr_obj.read_until(b'\r\n')
                self.instr_obj.write(b'LSR:ILEV 0\r\n')
                self.instr_obj.read_until(b'\r\n')
                self.instr_obj.write(b'LSR:STAT 0\r\n')
                self.instr_obj.read_until(b'\r\n')
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + 'no conection to Chilas'
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Close(self):
        '''
        closes the serial link to the Chilas TLS
        '''
        self.FUNC_NAME = ".Close()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.instr_obj:
                self.CheckBuffer()
                self.ZeroChilas()
                self.instr_obj.write(b'SYST:STAT 0\r\n')
                self.instr_obj.close()
                print('Laser system is off')
                print('conection to Chilas TLS closed')
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + 'no conection to Chilas'
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
    
    def FindChilas(self):
        """
        Goes through all listed serial ports looking for a chilas
        Once a port is found, return the port name
        """
    
        self.FUNC_NAME = self.FUNC_NAME + ".FindChilas()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME
    
        try:
            if sys.platform.startswith('win'):
                ports = ['COM%s'%(i+1) for i in range(256)]
            elif sys.platform.startswith('linux') or sys.platform.startswith('cygwin'):
                # this excludes your current terminal "/dev/tty"
                ports = glob.glob('/dev/tty[A-Za-z]*')
            elif sys.platform.startswith('darwin'):
                ports = glob.glob('/dev/tty.*')
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\nUnsupported platform'
                raise EnvironmentError('Unsupported platform')
        
            baud_rate = 57600

            for port in ports:
                try:
                    s = serial.Serial(port, baud_rate, timeout = 0.05, write_timeout = 0.1, inter_byte_timeout = 0.1, stopbits=serial.STOPBITS_ONE, parity = serial.PARITY_NONE)
                    #s.write(b'SYST:STAT 1\r\n')
                    #s.read_until(b'\n', size=None)
                    s.write(b'CMDL?\r\n')
                    s.read_until(b'\r\n',size=None)
                    s.write(b'*IDN?\r\n')
                    response = s.read_until(b'\r\n',size=None)
                    #Code=response.rsplit(b'\r\n')
                    print(response)
                    if b'Chilas' in response:
                        print(f'Chilas found at {port}')
                        self.ChilasPort = port
                        #s.write(b'SYST:STAT 0\r\n')
                        s.close()
                        break # stop the search for an Chilas at the first one you find   
                except(OSError, serial.SerialException):
                    # Ignore the errors that arise from non-Chilas serial ports
                    pass
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
        except EnvironmentError as e:
            print(self.ERR_STATEMENT)
            print(e)

    def IdentifyChilas(self):
        
        """
        Extract the Chilas identity string and version number
        """
        
        self.FUNC_NAME = ".IdentifyChilas()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.instr_obj.is_open:
                self.instr_obj.write(b'*IDN?\r\n')
                response = self.instr_obj.read_until(b'\r\n',size=None)
                Code=response.rsplit(b'\r\n')

                #return Code[1] if len(Code) > 1 else None

                # Need a more generic way to locate the ISBY string
                # because the ResetBuffer Call does not seem to be having any effect
                # Must encode the test string as bytes because Python 3.X is really pedantic
                #print(type('ISBY')) # type str #print(type(Code[i])) # type bytes
                count = -1
                for i in range(0,len(Code), 1): 
                    if b'Chilas' in Code[i]: 
                        count = i                
                        break
                return Code[count] if count>-1 else None
            
                # Pythonic method
                #https://stackoverflow.com/questions/4843158/how-to-check-if-a-string-is-a-substring-of-items-in-a-list-of-strings
                #matching = [s for s in Code if b'ISBY' in s]
                #return matching[0] if len(matching)>0 else None
            else:
                # Do nothing, no link to Chilas established
                pass
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def CheckBuffer(self):

        '''
        Funktion to check the output buffer
        '''
        self.FUNC_NAME = '.CheckBuffer()'
        self.ERR_STATEMENT = 'Error: ' + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.instr_obj:
                buffer = self.instr_obj.read()
                if len(buffer) > 1:
                    print(f'Buffer is: {buffer}')
                else:
                    print('Buffer is emty')
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\nno conection to Chilas'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def GetMaxLasCurr(self):
        '''
        prints the maximum laser current
        '''
        self.FUNC_NAME = '.GetMaxLasCurr()'
        self.ERR_STATEMENT = 'Error: ' + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            if self.instr_obj:
                self.instr_obj.write(b'LSR:IMAX?\r\n')
                response = self.instr_obj.read_until('\r\n', size=None)
                print(response)
            else:
                self.ERR_STATEMENT = self.ERR_STATEMENT + '\nno conection to Chilas'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    
    def SetLasCurrLev(self, laser_current_mA = 0.0):
        
        '''
        Set the laser current level
        '''
        
        self.FUNC_NAME = '.SetLasCurrLev()'
        self.ERR_STATEMENT = 'Error: ' + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.instr_obj.is_open
            c2 = True if 0 <= laser_current_mA <= self.max_lasercurr else False
            c10 = c1 and c2

            if c10:
                self.instr_obj.write(f'LSR:ILEV {laser_current_mA}\r\n'.encode())
                self.instr_obj.read_until(b'\r\n', size=None)
                print(f'set laser current to {laser_current_mA} mA')
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nno conection to Chilas TLS'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nlaser current must be a number in [0,...,250] mA'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
    
    def SetActuatorVoltage(self, actuator_number, actuator_voltage):

        '''
        Set Actuator and the voltage level
        '''

        self.FUNC_NAME = '.SetActuatorVoltage()'
        self.ERR_STATEMENT = 'Error: ' + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.instr_obj.is_open
            c2 = True if actuator_number in self.actuator_numbers else False 
            c3 = True if 0 <= actuator_voltage <= self.max_actuatorvoltage else False
            c10 = c1 and c2 and c3

            if c10:
                self.instr_obj.write(f'DRV:D {actuator_number} {actuator_voltage}\r\n'.encode())
                response = self.instr_obj.read_until(b'\r\n', size=None)
                #print(response)
                print(f'set actuator {actuator_number} to {actuator_voltage}V')
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nno conection to Chilas TLS'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\nactuator number must be in {self.actuator_numbers}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\nactuator voltage must be a float in [0,...,{self.max_actuatorvoltage}]'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Set_All_Actuators_without_This(self, skipped_actuator, voltage):
        '''
        Sets the voltage for all actuators without the given
        '''
        self.FUNC_NAME = '.Set_All_Actuators_without_This()'
        self.ERR_STATEMENT = 'Error: ' + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = self.instr_obj.is_open
            c2 = True if skipped_actuator in self.actuator_numbers else False 
            c3 = True if 0 <= voltage <= self.max_actuatorvoltage else False
            c10 = c1 and c2 and c3

            if c10:
                changing_actuators = self.actuator_numbers.copy()
                changing_actuators.remove(skipped_actuator)
                for actuator in changing_actuators:
                    self.instr_obj.write(f'DRV:D {actuator} {voltage}\r\n'.encode())
                    self.instr_obj.read_until(b'\r\n', size=None)
                #print(response)
                print(f'set all actuator without {skipped_actuator} to {voltage}V')
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nno conection to Chilas TLS'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\nskipped actuator must be in {self.actuator_numbers}'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + f'\nvoltage must be a float in [0,...,{self.max_actuatorvoltage}]'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def SetPhase(self, chn_no = 0, phase_voltage = 0.0):
        pass



#Chilas = Chilas_Iface(port_name='COM3')

#Chilas.GetMaxLasCurr()

#Chilas.Close()

