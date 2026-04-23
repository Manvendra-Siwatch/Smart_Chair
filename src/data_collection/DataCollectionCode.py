import serial
import csv
import time
from pynput import keyboard

# === CONFIG ===
PORT = 'COM6'               # Change as needed
BAUD = 9600
#CSV_FILE = 'labeled_posture_data.csv'
DURATION = 100000              # seconds
DEFAULT_LABEL = 'unknown'

# === GLOBAL ===
current_label = DEFAULT_LABEL
label_map = {
    'u': 'upright',
    's': 'slouching',
    'l': 'leaning_left',
    'r': 'leaning_right',
    'f': 'forward',
    'b': 'backward',
    'o': 'off_chair'
}

def on_press(key):
    global current_label
    try:
        char = key.char.lower()
        if char in label_map:
            current_label = label_map[char]
            print(f"[LABEL] {char} -> {current_label}")
    except AttributeError:
        pass  # Ignore special keys

def start_keyboard_listener():
    listener = keyboard.Listener(on_press=on_press)
    listener.start()
    return listener

def main():
    # CSV file is csv
    CSV_FILE = input("Enter the CSV file name to save data: ")
    CSV_FILE = CSV_FILE if CSV_FILE.endswith('.csv') else CSV_FILE + '.csv'

    listener = start_keyboard_listener()
    print("Press a key to label: u=Upright, s=Slouching, l=Left, r=Right, f=Forward, b=Back, o=Off")
    print(f"Logging for {DURATION} seconds...\n")

    with serial.Serial(PORT, BAUD, timeout=1) as ser, open(CSV_FILE, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['fsr1','fsr2','fsr3','fsr4','fsr5','fsr6','fsr7','fsr8','timestamp','label'])

        start = time.time()

        while time.time() - start < DURATION:
            line = ser.readline().decode('utf-8').strip()
            if line:
                try:
                    values = [float(x) for x in line.split(',')]
                    if len(values) == 8:
                        values.append(time.time())
                        values.append(current_label)
                        writer.writerow(values)
                        print(time.time())
                        print("Label:", current_label)
                        print(values[0], values[1])
                        print(values[4], values[7])
                        print(values[5], values[6])
                        print(values[2], values[3])
                        
                except ValueError:
                    print("Bad data:", line)

    listener.stop()
    print("\nData collection complete. File saved:", CSV_FILE)

if __name__ == "__main__":
    main()
