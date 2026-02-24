from pynput import keyboard
import time
import sys
import csv
import os
import statistics

# Chuỗi mục tiêu cần thu thập
TARGET_STRING = "maiquockhanh"

# Danh sách chứa dữ liệu thô của từng phím được gõ (theo thứ tự)
keystroke_data = []

# Chuỗi đã gõ hiện tại
typed_string = ""

# Dictionary tạm thời lưu thời gian nhấn của từng phím (theo vị trí)
current_press = {}

def reset_data():
    """Reset toàn bộ dữ liệu nếu chuỗi gõ sai và yêu cầu gõ lại từ đầu."""
    global keystroke_data, typed_string, current_press
    print("\nChuỗi gõ không khớp. Vui lòng gõ lại từ đầu.\n")
    keystroke_data = []
    typed_string = ""
    current_press = {}

def on_press(key):
    global current_press
    try:
        k = key.char  # Lấy ký tự nếu có
    except AttributeError:
        return  # Bỏ qua các phím không phải ký tự
    # Nếu đã đạt đủ ký tự của TARGET_STRING thì không thu thập thêm
    if len(typed_string) >= len(TARGET_STRING):
        return

    # Lưu thời gian nhấn cho vị trí hiện tại
    current_press[len(typed_string)] = time.time()
    print(f"Pressed: {k} at {current_press[len(typed_string)]:.4f}")

def on_release(key):
    global typed_string, keystroke_data, current_press
    try:
        k = key.char
    except AttributeError:
        return

    # Nếu không có dữ liệu nhấn cho vị trí hiện tại thì bỏ qua
    if len(typed_string) not in current_press:
        return

    release_time = time.time()
    press_time = current_press[len(typed_string)]
    dwell = release_time - press_time

    # Lưu sự kiện vào keystroke_data
    keystroke_data.append({
        'char': k,
        'press_time': press_time,
        'release_time': release_time,
        'hold_time': dwell
    })

    typed_string += k
    print(f"Released: {k} at {release_time:.4f} (hold: {dwell:.4f} sec)")
    print(f"Current typed string: {typed_string}")

    # Xóa thông tin nhấn của vị trí vừa hoàn thành
    if len(typed_string)-1 in current_press:
        del current_press[len(typed_string)-1]

    # Kiểm tra chuỗi gõ hiện tại có phải là tiền tố của TARGET_STRING không
    if not TARGET_STRING.startswith(typed_string):
        reset_data()
        return

    # Nếu chuỗi gõ đủ đúng TARGET_STRING, dừng listener
    if typed_string == TARGET_STRING:
        print("Đã hoàn thành chuỗi. Dừng thu thập dữ liệu.")
        return False

def compute_features(data):
    """
    Tính các đặc trưng cho chuỗi ký tự đã gõ:
      - Với mỗi ký tự: H.<char>_<i> (hold time)
      - Với mỗi cặp liên tiếp:
            DD.<char_i>_<i>.<char_j>_<j> = press_time[j] - press_time[i]
            UD.<char_i>_<i>.<char_j>_<j> = press_time[j] - release_time[i]
    """
    features = {}
    n = len(data)
    if n == 0:
        return features

    # Tính hold time cho từng ký tự
    for i in range(n):
        char = data[i]['char']
        features[f"H.{char}_{i}"] = round(data[i]['hold_time'], 4)

    # Tính các đặc trưng cho các cặp ký tự liên tiếp
    for i in range(n - 1):
        char_current = data[i]['char']
        char_next = data[i+1]['char']
        dd = data[i+1]['press_time'] - data[i]['press_time']
        ud = data[i+1]['press_time'] - data[i]['release_time']
        features[f"DD.{char_current}_{i}.{char_next}_{i+1}"] = round(dd, 4)
        features[f"UD.{char_current}_{i}.{char_next}_{i+1}"] = round(ud, 4)

    return features

def save_to_csv_append(filename, fieldnames, data_row):
    """
    Lưu dữ liệu ra file CSV. Nếu file đã tồn tại thì ghi tiếp (append),
    nếu không tồn tại thì tạo file mới và ghi header.
    """
    file_exists = os.path.exists(filename)
    mode = "a" if file_exists else "w"
    with open(filename, mode, newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(data_row)
    print(f"Dữ liệu đã được lưu vào file '{filename}' (mode: {mode}).")

def save_multiple_rows_to_csv_append(filename, fieldnames, data_rows):
    """
    Lưu nhiều dòng dữ liệu vào file CSV theo cách append.
    """
    file_exists = os.path.exists(filename)
    mode = "a" if file_exists else "w"
    with open(filename, mode, newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for row in data_rows:
            writer.writerow(row)
    print(f"Đã append {len(data_rows)} dòng vào file '{filename}' (mode: {mode}).")

print(f"Bắt đầu thu thập dữ liệu cho chuỗi: '{TARGET_STRING}'")
with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
    listener.join()

# Nếu chuỗi gõ không hoàn chỉnh (trường hợp reset không cho đến khi đúng)
if typed_string != TARGET_STRING:
    print("Không hoàn thành chuỗi gõ đúng. Thoát chương trình.")
    sys.exit()

# Tính toán đặc trưng
features = compute_features(keystroke_data)

# Đường dẫn file để lưu dữ liệu thô và đặc trưng phiên
raw_filename = "keystroke_raw.csv"
session_filename = "keystroke_session_features.csv"

# Lưu dữ liệu thô: ghi tiếp vào CSV từng dòng của keystroke_data
raw_fieldnames = ['char', 'press_time', 'release_time', 'hold_time']
save_multiple_rows_to_csv_append(raw_filename, raw_fieldnames, keystroke_data)
print(f"Dữ liệu thô đã được lưu vào '{raw_filename}'.")

# Lưu đặc trưng phiên (features)
session_fieldnames = list(features.keys())
save_to_csv_append(session_filename, session_fieldnames, features)
    
print("\nCác đặc trưng thu được:")
for key, value in features.items():
    print(f"{key}: {value}")
