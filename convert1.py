import re
import matplotlib.pyplot as plt


class PinPoint:
    """代表ADR文件中的一个引脚点"""

    def __init__(self, no, x, y, side):
        self.no = no
        self.x = x
        self.y = y
        self.side = side


def read_rut_file_for_offset(filepath):
    """
    从.RUT文件中读取偏移量 (OFFSET-X, OFFSET-Y)。

    Args:
        filepath (str): .RUT文件的路径。

    Returns:
        tuple: 包含 (offset_x, offset_y) 的元组，如果未找到则返回 (0, 0)。
    """
    offset_x, offset_y = 0.0, 0.0
    with open(filepath, 'r') as f:
        for line in f:
            match_x = re.search(r'\(OFFSET-X:(-?\d+\.\d+)\)', line)
            match_y = re.search(r'\(OFFSET-Y:(-?\d+\.\d+)\)', line)
            if match_x:
                offset_x = float(match_x.group(1))
            if match_y:
                offset_y = float(match_y.group(1))

            # 一旦找到两个偏移量就停止读取
            if match_x and match_y:
                break
    return offset_x, offset_y


def extract_coordinates(filepath):
    """
    从.RUT文件中提取G00和G01的坐标点。

    Args:
        filepath (str): .RUT文件的路径。

    Returns:
        list: 包含 (x, y) 坐标元组的列表。
    """
    coordinates = []
    with open(filepath, 'r') as f:
        for line in f:
            if line.startswith('G00') or line.startswith('G01'):
                match = re.search(r'X(-?\d+\.\d+)Y(-?\d+\.\d+)', line)
                if match:
                    x = float(match.group(1))
                    y = float(match.group(2))
                    coordinates.append((x, y))
    return coordinates


def read_adr_file(filepath):
    """
    从.ADR文件中读取引脚点信息。

    Args:
        filepath (str): .ADR文件的路径。

    Returns:
        list: 包含 PinPoint 对象的列表。
    """
    pins = []
    with open(filepath, 'r') as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 4:
                try:
                    no = parts[0]
                    x = float(parts[1][1:])  # 去掉 'X'
                    y = float(parts[2][1:])  # 去掉 'Y'
                    side = parts[3]
                    pins.append(PinPoint(no, x, y, side))
                except (ValueError, IndexError):
                    continue
    return pins


def plot_jig(rut_file, adr_file, title, is_up_jig=False):
    """
    绘制治具的图形和引脚点。

    Args:
        rut_file (str): .RUT文件的路径。
        adr_file (str): .ADR文件的路径。
        title (str): 图像的标题。
        is_up_jig (bool): 如果为True，则对坐标进行镜像翻转。
    """
    # 提取偏移量
    offset_x, offset_y = read_rut_file_for_offset(rut_file)

    # 提取坐标点
    coordinates = extract_coordinates(rut_file)

    # 提取引脚点
    pins = read_adr_file(adr_file)

    # 绘制图形
    plt.figure(figsize=(8, 6))

    if coordinates:
        x_coords = [p[0] + offset_x for p in coordinates]
        y_coords = [p[1] + offset_y for p in coordinates]

        # 如果是上治具，对X坐标进行镜像翻转
        if is_up_jig:
            x_coords = [-x for x in x_coords]

        # 绘制线条
        plt.plot(x_coords, y_coords, 'g-')
        # 连接首尾点形成闭合图形
        plt.plot([x_coords[-1], x_coords[0]], [y_coords[-1], y_coords[0]], 'g-')

    if pins:
        pin_x = [p.x + offset_x for p in pins]
        pin_y = [p.y + offset_y for p in pins]

        # 如果是上治具，对X坐标进行镜像翻转
        if is_up_jig:
            pin_x = [-x for x in pin_x]

        # 绘制引脚点
        plt.scatter(pin_x, pin_y, color='k', marker='o', s=10)

    plt.title(title)
    plt.xlabel('X Coordinate')
    plt.ylabel('Y Coordinate')
    plt.grid(True)
    plt.axis('equal')  # 确保x和y轴的比例一致
    plt.show()


# --- 主程序逻辑 ---
if __name__ == "__main__":
    # 假设你的文件放在项目根目录下的 'Jig_Info' 文件夹中
    # 请根据实际文件名和路径修改
    up_jig_rut = 'doc/G8360-TEST-TOP-JIGUNIT1.rut'
    up_jig_adr = 'doc/G8360-TEST.ADR'
    down_jig_rut = 'doc/G8360-TEST-BOT-JIGUNIT1.rut'
    down_jig_adr = 'doc/G8360-TEST.ADR'

    # 绘制上治具
    plot_jig(up_jig_rut, up_jig_adr, "G8360 Top Jig Unit 1", is_up_jig=True)

    # 绘制下治具
    plot_jig(down_jig_rut, down_jig_adr, "G8360 Bottom Jig Unit 1")