import serial
import csv
import numpy as np
from collections import deque
from scipy.fft import rfft,rfftfreq

ser = serial.Serial('COM8',115200)

file = open('moto_ml_dataset.csv','w',newline='')
writer = csv.writer(file)

writer.writerow([
"Time",
"Acc_X",
"Acc_Y",
"Acc_Z",
"Acc_Magnitude",
"RMS_Vibration",
"Mean_Vibration",
"StdDev_Vibration",
"Peak_Vibration",
"Crest_Factor",
"Dominant_Frequency",
"Vibration_Slope",
"Spike_Count",
"Temperature",
"Temperature_Rate",
"Health_Label"
])

vibration_window = deque(maxlen=64)

prev_temp = None
prev_rms = None

while True:

    line = ser.readline().decode(errors='ignore')

    if "Time:" in line:

        try:

            parts = line.split(",")

            time = float(parts[0].split(":")[1].replace(" ms",""))

            rms = float(parts[1].split(":")[1].replace(" m/s2",""))
            peak = float(parts[2].split(":")[1].replace(" m/s2",""))
            std = float(parts[3].split(":")[1])

            mean = float(parts[4].split(":")[1])

            accx = float(parts[5].split(":")[1])
            accy = float(parts[6].split(":")[1])
            accz = float(parts[7].split(":")[1])

            spike = int(parts[8].split(":")[1])

            temp = float(parts[9].split(":")[1].replace(" C",""))

            # Acc magnitude
            acc_mag = np.sqrt(accx**2 + accy**2 + accz**2)

            # Crest factor
            crest = peak / rms if rms!=0 else 0

            # FFT
            vibration_window.append(rms)

            if len(vibration_window) >= 32:

                signal = np.array(vibration_window)

                fft_vals = np.abs(rfft(signal))
                freqs = rfftfreq(len(signal),1)

                dom_freq = freqs[np.argmax(fft_vals)]

            else:
                dom_freq = 0

            # Vibration slope
            if prev_rms is None:
                slope = 0
            else:
                slope = rms - prev_rms

            prev_rms = rms

            # Temperature rate
            if prev_temp is None:
                temp_rate = 0
            else:
                temp_rate = temp - prev_temp

            prev_temp = temp

            # Health label
            if rms > 10 or temp > 35 or spike == 1:
                label = 1
            else:
                label = 0

            writer.writerow([
                time,
                accx,
                accy,
                accz,
                acc_mag,
                rms,
                mean,
                std,
                peak,
                crest,
                dom_freq,
                slope,
                spike,
                temp,
                temp_rate,
                label
            ])

            file.flush()

            print("Saved row:",time)

        except:
            pass