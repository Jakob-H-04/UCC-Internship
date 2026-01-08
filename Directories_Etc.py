# How to create, set directories etc
# 2 - 12 - 2025

#import sys # not sure if this is needed
import os # module for interfacing with the os
from datetime import datetime
import time
import numpy as np



# https://docs.python.org/3/library/sys.html
# https://docs.python.org/3/library/os.html

# check the name of the current directory
print(os.getcwd())

# create a directory inside the current working directory
dir_name = "Chilas_Sweep_Data\\ChilasTLS,03_12_2025_09_23\\"
next_dir_name = 'ChilasTLS,03_12_2025_09_23\\'
#print(os.getcwd())

# This will check if the directory exists
# Can change the location of the working directory to the new directory
'''
if os.path.isdir(dir_name):
    # the directory exists already, no need to create it
    os.chdir(dir_name)

    print(os.getcwd())
else:
    # the directory does not exist, it must be created
    os.mkdir(dir_name)
    os.chdir(dir_name)
    print(os.getcwd())

if os.path.isdir(next_dir_name):
    # the directory exists already, no need to create it
    os.chdir(next_dir_name)

    print(os.getcwd())
else:
    # the directory does not exist, it must be created
    os.mkdir(next_dir_name)
    os.chdir(next_dir_name)
    print(os.getcwd())

os.chdir('..')
print(os.getcwd())
#'''

def name_first_subdir():
    '''
    creates the str for the dir in Chilas_Sweep_Data in the firmat "Chilas_TLS_DD.MM.JJJJ_hh.mm"
    '''
    now = datetime.now()
    return f'Chilas_TLS_{now:%d.%m.%Y_%H.%M}'
'''
first_subdir = name_first_subdir()
print(first_subdir)
time.sleep(60)
first_subdir = name_first_subdir()

print(first_subdir)
#'''
'''
list1 = [2, 3, 5, 9]
array = np.array(list1)
array = np.append(array, list1)
print('Yes') if isinstance(array, list) else print('no')
#'''
