import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import find_peaks, peak_widths
import os

class txt_File(object):

    def __init__(self):
        
        self.MOD_NAME_STR = 'Work_With_Exxported_Trace'
        self.FUNC_NAME = ".txt_File()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

    def Save_Trace(self, file_name, x, y, comment=None, folder_address=None):
        '''
        Creates or overwrites a text file with the given file_name,
        the first line will be the comment if it's not None and then follow the x_y pairs all in there own line
        
        file_name must be a string without wihte spaces
        x and y has to be lists that have the same lenth
        comment has to be None or a sring, if '\n' is used in the string don't forget to put a '#' directly behind it
        '''
        self.FUNC_NAME = ".Save_Trace()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c1 = isinstance(x, list) and isinstance(y, list)
            c2 = len(x) == len(y)
            c3 = True if isinstance(file_name, str) and ' ' not in file_name else False
            c4 = True if isinstance(comment, str) or comment is None else False
            c5 = True if isinstance(folder_address, str) or folder_address is None else False
            c10 = c1 and c2 and c3 and c4

            if c10:
                if file_name[-4:] != '.txt':
                    file_name += '.txt'
                if folder_address is None:
                    path = file_name
                else:
                    path = f'{folder_address}/{file_name}'
                value_list = []
                for i in range(0,len(x)):
                    x_y = (f'{x[i]},{y[i]}\n')
                    value_list.append(x_y)
                with open(path, 'w') as f:
                    if comment.startswith('#'):
                        f.write(comment+'\n')
                    elif comment is not None:
                        f.write('#'+comment+'\n')
                    else:
                        pass

                    f.writelines(value_list)
                print(f'saved trace in "{file_name}"')
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nx and y has to be lists'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nx and y must have the same length'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfile_name must be a wite space free string'
                if not c4:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\ncomment must be a string or None'
                if not c5:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfolder_address must be a string or None'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Get_Exported_Trace(self, file_name, folder_address=None):
        '''
        Gets the trace data from a file and returns all x and all y values in lists and the comments in a string 
        in the format: x_list, y_list, comments
        '''
        self.FUNC_NAME = ".Plot_Exported_Trace()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            x_nm = []
            y_dBm = []
            comments = ''

            c1 = True if isinstance(file_name, str) and ' ' not in file_name else False
            c2 = True if isinstance(folder_address, str) or folder_address == None else False
            c10 = c1 and c2

            if c10:
                if file_name[-4:] != '.txt':
                    file_name = file_name+'.txt'
                if folder_address is None:
                    path = file_name
                else:
                    path = f'{folder_address}/{file_name}'
                with open(path, 'r') as f:
                    for line in f:
                        line.strip()
                        if line.startswith('#'):
                            line.strip('#')
                            coments += line
                        elif line == '\n' or not line:
                            continue
                        else:
                            xy = line.split(',')
                            x = float(xy[0])
                            y = float(xy[-1])
                            x_nm.append(x)
                            y_dBm.append(y)
                x_nm_arr = np.array(x_nm)
                y_dBm_arr = np.array(y_dBm)
                return x_nm_arr, y_dBm_arr, comments
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfile_name must be a white space free string'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfolder_address must be a string or None'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Plot_Exported_Trace(self, file_name, folder_address=None):
        '''
        Gets the trace data from a file and creates a plot with it,
        this plot file has the same name as the text file the data comes from just with the ending .jpg
        '''
        self.FUNC_NAME = ".Plot_Exported_Trace()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            x_list = []
            y_list = []
            title = ''

            c1 = True if isinstance(file_name, str) and ' ' not in file_name else False
            c2 = True if isinstance(folder_address, str) or None else False
            c10 = c1 and c2

            if c10:
                if file_name[-4:] != '.txt':
                    file_name = file_name+'.txt'
                if folder_address is None:
                    path = file_name
                else:
                    path = f'{folder_address}\\{file_name}'
                with open(path, 'r') as f:
                    for line in f:
                        line_striped = line.strip()
                        if line_striped.startswith('#'):
                            line_cleaned = line_striped.strip('#')
                            title = title + line_cleaned
                        elif line_striped == '\n' or not line:
                            continue
                        else:
                            xy = line_striped.split(',')
                            x = float(xy[0])
                            y = float(xy[-1])
                            x_list.append(x)
                            y_list.append(y)
                x_nm = np.array(x_list)
                y_dBm = np.array(y_list)

                plt.figure()
                plt.plot(x_nm, y_dBm, marker = ' ', linestyle = '-', color = 'b')
                plt.xlabel('wavelength in nm')
                plt.xlim(min(x_nm), max(x_nm))
                plt.ylabel('power in dBm')
                plt.ylim(-80, 20)
                plt.title(title)
                plt.grid()

                plot_name = path[:-4] + '.jpg'
                plt.savefig(fname=plot_name)
                plt.close()
                print('plot is saved as ' + plot_name)
            else:
                if not c1:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfile_name must be a white space free string'
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\nfolder_address must be a string or None'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)
    
    def Get_Peaks(self, x_nm, y_dBm):
        '''
        Gets the peaks and returns an array with the positiones in the y array like: [34, 126, 589, 845, 798]
        so y[34] would be a peak
        '''
        self.FUNC_NAME = ".Get_Peaks()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        try:
            c2 = True if isinstance(x_nm, list) or isinstance(x_nm, np.ndarray) else False
            c3 = True if isinstance(y_dBm, list) or isinstance(y_dBm, np.ndarray) else False
            c4 = True if len(x_nm)==len(y_dBm) else False
            c10 = c2 and c3 and c4

            if c10:
                if isinstance(x_nm, list):
                    x_nm = np.array(x_nm)
                if isinstance(y_dBm, list):
                    y_dBm = np.array(y_dBm)
                peaks, properties = find_peaks(y_dBm, distance=5, height=-70, width=5, prominence=10)

                return peaks, properties
            else:
                if not c2:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n x_nm has to be a list or numpy array'
                if not c3:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n y_dBm has to be a list or numpy array'
                if not c4:
                    self.ERR_STATEMENT = self.ERR_STATEMENT + '\n the lists x_nm and y_dBm must have the same length'
                raise Exception
        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)

    def Get_Peak_Widths(self, x_data, y_data, peaks, properties, drop):
        """
        Compute peak widths at a fixed vertical drop below each peak.

        Returns widths in x-units.
        """

        prominences = properties["prominences"]

        widths_x = []
        left_x = []
        right_x = []
        valid_peaks = []

        for p, prom in zip(peaks, prominences):
            if prom <= drop:
                continue  # cannot measure width at this drop

            rel_height = drop / prom  # scalar ✔

            width, _, left_ip, right_ip = peak_widths(y_data, [p], rel_height=rel_height)

            # Convert index positions to x-units
            lx = np.interp(left_ip[0], np.arange(len(x_data)), x_data)
            rx = np.interp(right_ip[0], np.arange(len(x_data)), x_data)

            widths_x.append(rx - lx)
            left_x.append(lx)
            right_x.append(rx)
            valid_peaks.append(p)

        widths_x = np.array(widths_x)
        left_x = np.array(left_x)
        right_x = np.array(right_x)
        valid_peaks = np.array(valid_peaks)
        return widths_x, left_x, right_x
    
    def Collect_Characterisation_Data(self, folder_path):
        '''
        !!! works only for measurements after the 7th of January 2026 !!!
        '''
        '''
        This funktion goes to the folder_path and surches for the trace data files reads out the data and folder names before and generates a text file 
        in the format of:
        #OSA settings
        #I_las, V_0, V_1, V_3, V_4, V_5, peak_power, peak_wavelength, peak_width, no_peaks, SMSR, OSNR
        value1 I_las, val1 V_0, ...
        val2 I_las, val2 V_0, ...
        
        :param folder_path: Has to be the path to a folder that is created by the Chilas_Characterisation file and looks like 'Chilas_TLS_DD.MM.YYYY_HH.mm'
        '''

        self.FUNC_NAME = ".Collect_Characterisation_Data()" # use this in exception handling messages
        self.ERR_STATEMENT = "Error: " + self.MOD_NAME_STR + self.FUNC_NAME

        discription = 'I_las_mA;Actuator_0_V;Actuator_1_V;Actuator_2_V;Actuator_3_V;Actuator_4_V;Actuator_5_V;activ_actuator_number;peak_power;peak_wavelength;peak_width;number_of_peaks;total_power;SMSR;OSNR\n'
        value_list = []
        try:
            os.chdir(folder_path)
            folders_I = os.listdir()
            print(folders_I)
            '''
            Go throught the folder and axtract I_las, voltige of the active and other inputs then read peaks and rest and write them in a new txt file in the folder_path folder
            '''
            for folder_I in folders_I:
                if folder_I.startswith('Lasercurr_'):
                    I_las_mA = folder_I.strip('Lasercurr_mA')
                    #print(I_las_mA)
                    os.chdir(folder_I)
                    folders_Activ_Trace = os.listdir()
                    #print(folders_Activ_Trace)
                    for folder_Activ_Trace in folders_Activ_Trace:
                        if folder_Activ_Trace.startswith('Activ_Actuator_'):
                            Activ_Actuator = folder_Activ_Trace.strip('Activ_Actuator_')
                            #print(Activ_Actuator)
                            os.chdir(folder_Activ_Trace)
                            folders_Passiv_V = os.listdir()
                            #print(folders_Passiv_V)
                            for folder_Passiv_V in folders_Passiv_V:
                                if folder_Passiv_V.startswith('Rest_Actuators_'):
                                    Rest_Voltage = folder_Passiv_V.strip('Rest_Actuators_V')
                                    #print(Rest_Voltage)
                                    os.chdir(folder_Passiv_V)
                                    files_Activ_V = os.listdir()
                                    #print(folders_Activ_V)
                                    for file_Activ_V in files_Activ_V:
                                        if file_Activ_V.startswith('Activ_Actuator_') and file_Activ_V.endswith('.txt'):
                                            Activ_Voltage = file_Activ_V.strip('Activ_Actuator_V.txt')
                                            #print(Activ_Voltage)
                                            Actuator_values = [0, 0, 0, 0, 0, 0]
                                            for i in range(0, len(Actuator_values)):
                                                Actuator_values[i] += float(Rest_Voltage)
                                            Actuator_values[int(Activ_Actuator)] = float(Activ_Voltage)
                                            first_part_values = f'{I_las_mA};{Actuator_values[0]};{Actuator_values[1]};{Actuator_values[2]};{Actuator_values[3]};{Actuator_values[4]};{Actuator_values[5]};{Activ_Actuator}'
                                            #print(first_part_values)
                                            with open(file_Activ_V, 'r') as f:
                                                next(f)
                                                second_line = next(f)
                                                second_part_values = second_line.strip(' #v\n')
                                            values = first_part_values+';'+second_part_values+'\n'
                                            #print(values)
                                            value_list.append(values)
                                        else:
                                            pass
                                    os.chdir('..')
                                else:
                                    pass
                            os.chdir('..')
                        else:
                            pass
                    os.chdir('..')
                else:
                    pass
            #print(value_list)
            with open('Settings.txt', 'r') as s:
                Settings = s.read()
            Settings += '\n'
            with open('Summarised_Data.csv', 'w') as d:
                d.write(Settings)
                d.write(discription)
                d.writelines(value_list)

        except Exception as e:
            print(self.ERR_STATEMENT)
            print(e)