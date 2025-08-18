import re
import matplotlib.pyplot as plt
import os



# --- Step 1: 定义文件处理和计算所需的函数 ---

# 定义一个函数来读取.RUT 文件并提取offset坐标
def read_rut_file_for_offset(file_path):
    x_offset, y_offset = 0.0, 0.0
    with open(file_path, "r") as file:
        for line in file:
            if "(OFFSET-X:" in line:
                x_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
            elif "(OFFSET-Y:" in line:
                y_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
                break # 读取完X,Y坐标后,结束当前文件读取
    return x_offset, y_offset

# 定义一个函数来读取 RUT文件并提取G代码坐标

def extract_coordinates(file_path):
    coordinates = []
    with open(file_path, "r") as file:
        for line in file:
            if line.startswith("G01") or line.startswith("G00"):
                match = re.search(r"X(-?\d+\.\d+)Y(-?\d+\.\d+)", line)
                if match:
                    x, y = map(float, match.groups())
                    coordinates.append((x, y))
    return coordinates

# 定义一个函数，用于计算两条线段的交点
def calculate_intersection_point(coord1, coord2, coord3, coord4):
    try:
        k1 = (coord2[1] - coord1[1]) / (coord2[0] - coord1[0])
        b1 = coord1[1] - k1 * coord1[0]
    except ZeroDivisionError:
        k1 = float('inf')

    try:
        k2 = (coord4[1] - coord3[1]) / (coord4[0] - coord3[0])
        b2 = coord3[1] - k2 * coord3[0]
    except ZeroDivisionError:
        k2 = float('inf')

    if k1 == k2:
        return None # 平行或重合

    if k1 == float('inf'):
        x_intersection = coord1[0]
        y_intersection = k2 * x_intersection + b2
    elif k2 == float('inf'):
        x_intersection = coord3[0]
        y_intersection = k1 * x_intersection + b1
    else:
        x_intersection = (b2 - b1) / (k1 - k2)
        y_intersection = k1 * x_intersection + b1

    return (x_intersection, y_intersection)

# 定义一个类,表示ADR文件中的pin点
class PinPoint:
    def __init__(self, no, x, y, side):
        self.no = no
        self.x = x
        self.y = y
        self.side = side

# 定义一个函数,读取ADR文件并提取pin点
def read_adr_file(file_path):
    pin_points = []
    with open(file_path, "r") as file:
        for line in file:
            parts = line.split()
            if len(parts) >= 6:
                no = int(parts[0])
                x = float(parts[2])
                y = float(parts[4])
                side = parts[5]
                pin_points.append(PinPoint(no, x, y, side))
    return pin_points


# --- Step 2: 主逻辑开始 ---

# 定义输入文件名
input_files_up = ["doc/G8360-TEST-TOP-JIGUNIT1.rut", "doc/G8360-TEST-TOP-JIGUNIT2.rut"]
input_files_down = ["doc/G8360-TEST-BOT-JIGUNIT3.rut", "doc/G8360-TEST-BOT-JIGUNIT2.rut", "doc/G8360-TEST-BOT-JIGUNIT1.rut"]
adr_file = 'doc/G8360-TEST.ADR'

# 读取所有偏移量
offsets_up = [read_rut_file_for_offset(f) for f in input_files_up]
offsets_down = [read_rut_file_for_offset(f) for f in input_files_down]

# 读取所有坐标
coords_up = [extract_coordinates(f) for f in input_files_up]
coords_down = [extract_coordinates(f) for f in input_files_down]

# 将up side坐标点以Y轴为对称轴进行翻转 (X坐标取反)
coords_up_flipped = []
for coords in coords_up:
    coords_up_flipped.append([(-x, y) for x, y in coords])

# (可选步骤，原始PDF中有此逻辑) 计算交点并替换首尾点
# 注意：对于简单的正方形示例，此步骤不是必需的，但为了忠实于PDF逻辑而保留
# for coord_set in coords_up_flipped:
#     if len(coord_set) >= 4:
#         intersection = calculate_intersection_point(coord_set[0], coord_set[1], coord_set[-2], coord_set[-1])
#         if intersection:
#             new_coords = coord_set[1:-1]
#             new_coords.append(intersection)
#             coord_set[:] = new_coords
# for coord_set in coords_down:
#      if len(coord_set) >= 4:
#         intersection = calculate_intersection_point(coord_set[0], coord_set[1], coord_set[-2], coord_set[-1])
#         if intersection:
#             new_coords = coord_set[1:-1]
#             new_coords.append(intersection)
#             coord_set[:] = new_coords

# 为每个坐标点加上偏移量
final_coords_up = []
for i in range(len(coords_up_flipped)):
    x_offset, y_offset = offsets_up[i]
    final_coords_up.append([(x + x_offset, y + y_offset) for x, y in coords_up_flipped[i]])

final_coords_down = []
for i in range(len(coords_down)):
    x_offset, y_offset = offsets_down[i]
    final_coords_down.append([(x + x_offset, y + y_offset) for x, y in coords_down[i]])

# 读取并处理ADR文件
pin_list = read_adr_file(adr_file)
pin_list_A = [pin for pin in pin_list if pin.side == 'A']
pin_list_B = [pin for pin in pin_list if pin.side == 'B']

# --- Step 3: 绘图 ---

# 绘制 Up Jig
plt.figure(figsize=(10, 10))
colors = ['green', 'blue', 'red']
labels = ['Bottom Side', 'Middle Side', 'Upper Side']

for i in range(len(final_coords_up)):
    coords = final_coords_up[i]
    if coords:
        # 添加第一个点到末尾，以闭合图形
        coords.append(coords[0])
        x_coords, y_coords = zip(*coords)
        plt.plot(x_coords, y_coords, color=colors[i], label=labels[i])

# 绘制Pin点
if pin_list_A:
    x_coords_a = [pin.x for pin in pin_list_A]
    y_coords_a = [pin.y for pin in pin_list_A]
    plt.scatter(x_coords_a, y_coords_a, color="black", s=10, label="Pin List Up (A)")

plt.title("Coordinates Plot up Jig")
plt.xlabel("X Coordinate")
plt.ylabel("Y Coordinate")
plt.legend()
plt.grid(True)
plt.axis('equal')
plt.show()

# 绘制 Down Jig
plt.figure(figsize=(10, 10))
for i in range(len(final_coords_down)):
    coords = final_coords_down[i]
    if coords:
        # 添加第一个点到末尾，以闭合图形
        coords.append(coords[0])
        x_coords, y_coords = zip(*coords)
        plt.plot(x_coords, y_coords, color=colors[i], label=labels[i])

# 绘制Pin点
if pin_list_B:
    x_coords_b = [pin.x for pin in pin_list_B]
    y_coords_b = [pin.y for pin in pin_list_B]
    plt.scatter(x_coords_b, y_coords_b, color="black", s=10, label="Pin List down (B)")

plt.title("Coordinates Plot down Jig")
plt.xlabel("X Coordinate")
plt.ylabel("Y Coordinate")
plt.legend()
plt.grid(True)
plt.axis('equal')
plt.show()


