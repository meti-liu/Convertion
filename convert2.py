# parameters
# up jig rut files
input_file_up_upper = "up-upper.rut"
input_file_up_middle = "up-middle.rut"
input_file_up_bottom = "up-bottom.rut"
# down jig rut files
input_file_down_upper = "down-upper.rut"
input_file_down_middle = "down-middle.rut"
input_file_down_bottom = "down-bottom.rut"

import re
import matplotlib.pyplot as plt
# 定义一个函数来读取 .RUT 文件并提取offset坐标
# (OFFSET-X:0.0)
# (OFFSET-Y:122.7725)
# 读取完上述X，Y坐标后，结束当前文件读取
def read_rut_file_for_offset(file_path):
    with open(file_path, "r") as file:
        for line in file:
            if "(OFFSET-X:" in line:
                x_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
            elif "(OFFSET-Y:" in line:
                y_offset = float(re.search(r"[-+]?\d*\.\d+|\d+", line).group())
                break
    return x_offset, y_offset

# 定义一个函数来读取 .RUT 文件并提取坐标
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

# 定义个函数，显示坐标，并使相邻点和首尾相连，并自定义颜色
def plot_coordinates(coordinates, x_offset, y_offset, color="blue"):
# 提取X和Y坐标
x_coords = [x + x_offset for x, y in coordinates]
y_coords = [y + y_offset for x, y in coordinates]
# 在图中绘制坐标点
plt.plot(x_coords, y_coords, marker="o", color=color)
# 连接相邻点
plt.plot(x_coords + [x_coords[0]], y_coords + [y_coords[0]], color=color)
# 设置图形标题和坐标轴标签
plt.title("Coordinates Plot")
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
# 显示图形
plt.grid()
plt.axis("equal")
plt.show()



