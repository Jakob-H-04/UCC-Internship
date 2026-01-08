'''
hack around with scipy to find out how I want to define a peak and detect it
'''
import Work_With_Exported_Trace_Lib
from scipy.signal import find_peaks, peak_widths
import matplotlib.pyplot as plt
import numpy as np

wwet = Work_With_Exported_Trace_Lib.txt_File()

x, y, comment = wwet.Get_Exported_Trace('peak_search_test_trace', None)


# Detect peaks
peaks, properties = wwet.Get_Peaks(x, y)

print(peaks)

width_x = wwet.Get_Peak_Widths(x=x, y=y, peaks=peaks, properties=properties, drop=3)
print(width_x)
'''
widths, h_eval, left_ips, right_ips = peak_widths(y, peaks, rel_height=0.5)

left_x  = np.interp(left_ips, np.arange(len(x)), x)
right_x = np.interp(right_ips, np.arange(len(x)), x)
widths_x = right_x - left_x

print(h_eval)
print(widths_x)
#'''
# --- Plot ---
plt.figure()
plt.plot(x, y, label="raw")
plt.plot(x[peaks], y[peaks], "xr", label="peaks")

plt.legend()
plt.grid()
plt.show()