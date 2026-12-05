import tkinter as tk
import math
import random
from typing import Optional, Tuple, List

class Point3D:
    def __init__(self, x: float, y: float, z: float):
        self.x = x
        self.y = y
        self.z = z

    def project(self, width: float, height: float,
                angle_x: float = 0.5,
                angle_y: float = 0.5,
                scale: float = 200,
                distance: float = 4) -> Optional[Tuple[float, float]]:
        y1 = self.y * math.cos(angle_x) - self.z * math.sin(angle_x)
        z1 = self.y * math.sin(angle_x) + self.z * math.cos(angle_x)
        x2 = self.x * math.cos(angle_y) + z1 * math.sin(angle_y)
        z2 = -self.x * math.sin(angle_y) + z1 * math.cos(angle_y)
        if z2 > -distance:
            factor = scale / (z2 + distance)
            x_proj = x2 * factor + width // 2
            y_proj = -y1 * factor + height // 2
            return x_proj, y_proj
        return None

    def __add__(self, other):
        return Point3D(
            self.x + other.x,
            self.y + other.y,
            self.z + other.z
        )

    def __mul__(self, scalar):
        return Point3D(
            self.x * scalar,
            self.y * scalar,
            self.z * scalar
        )

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    def __truediv__(self, scalar):
        return Point3D(
            self.x / scalar,
            self.y / scalar,
            self.z / scalar
        )

class SurfaceVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторная работа №12 - Вариант 4")
        self.root.geometry("1200x800")
        self.surface_type = "bezier"
        self.control_points: List[List[Point3D]] = []
        self.curve_points: List[Point3D] = []
        self.subdivision_level = 0
        self.max_subdivisions = 5
        self.bezier_resolution = 30
        self.bezier_t = 0.5
        self.grid_size_x = 6
        self.grid_size_y = 6
        self.angle_x = 0.5
        self.angle_y = 0.5
        self.scale = 200
        self.create_widgets()
        self.init_default_points()
        self.draw_surface()

    def create_widgets(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH,expand=True,padx=5,pady=5)
        control_frame = tk.Frame(main_frame,width=250,bg="#f0f0f0",relief=tk.RAISED, bd=1)
        control_frame.pack(side=tk.LEFT,fill=tk.Y,padx=(0, 5))
        control_frame.pack_propagate(False)

        tk.Label(control_frame,text="Управление",font=("Arial", 12, "bold"),bg="#4a6fa5",fg="white",pady=5).pack(fill=tk.X)
        tk.Label(control_frame,text="Тип алгоритма:",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(10, 0))
        self.surface_var = tk.StringVar(value="bezier")
        tk.Radiobutton(control_frame,text="Квадратичная кривая Безье",variable=self.surface_var,value="bezier",command=self.change_surface_type,bg="#f0f0f0").pack(anchor=tk.W, padx=15, pady=2)
        tk.Radiobutton(control_frame,text="Кривая Чайкина",variable=self.surface_var,value="chaikin",command=self.change_surface_type,bg="#f0f0f0").pack(anchor=tk.W, padx=15, pady=2)
        tk.Radiobutton(control_frame,text="Поверхность Ду-Сабина",variable=self.surface_var,value="doosabin",command=self.change_surface_type,bg="#f0f0f0").pack(anchor=tk.W, padx=15, pady=2)
        tk.Frame(control_frame,height=2,bg="#cccccc").pack(fill=tk.X, pady=10, padx=10)
        tk.Label(control_frame,text="Количество контрольных точек:",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)

        self.points_label = tk.Label(control_frame,text="0",bg="#f0f0f0",font=("Arial", 12, "bold"))
        self.points_label.pack(anchor=tk.W, padx=10, pady=3)

        btn_frame = tk.Frame(control_frame, bg="#f0f0f0")
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(btn_frame,text="Добавить точку",command=self.add_point,).pack(fill=tk.X, pady=2)
        tk.Button(btn_frame,text="Удалить точку",command=self.remove_point,bg="#f8d7da").pack(fill=tk.X, pady=2)
        tk.Button(btn_frame,text="Сбросить",command=self.init_default_points,bg="#e6f2ff").pack(fill=tk.X, pady=2)
        tk.Frame(control_frame,height=2,bg="#cccccc").pack(fill=tk.X, pady=10, padx=10)
        tk.Label(control_frame,text="Уровень разбиения:",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)

        subdiv_frame = tk.Frame(control_frame,bg="#f0f0f0")
        subdiv_frame.pack(fill=tk.X, padx=10, pady=5)

        self.subdiv_label = tk.Label(subdiv_frame,text="0",bg="#f0f0f0",font=("Arial", 14, "bold"))
        self.subdiv_label.pack(side=tk.LEFT)

        tk.Button(subdiv_frame,text="+",command=self.increase_subdivision,bg="#d4edda",width=3).pack(side=tk.RIGHT, padx=2)
        tk.Button(subdiv_frame,text="-",command=self.decrease_subdivision,bg="#f8d7da",width=3).pack(side=tk.RIGHT, padx=2)
        tk.Frame(control_frame,height=2,bg="#cccccc").pack(fill=tk.X, pady=10, padx=10)
        tk.Label(control_frame,text="Параметр t (Безье):",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)

        self.t_scale = tk.Scale(control_frame,from_=0,to=1,resolution=0.01,orient=tk.HORIZONTAL,bg="#f0f0f0",command=self.change_t)
        self.t_scale.set(0.5)
        self.t_scale.pack(fill=tk.X, padx=10)

        tk.Label(control_frame,text="Количество разбиений кривой:",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10, pady=(5, 0))

        bezier_frame = tk.Frame(control_frame,bg="#f0f0f0")

        bezier_frame.pack(fill=tk.X, padx=10, pady=5)

        self.bezier_res_label = tk.Label(bezier_frame,text=str(self.bezier_resolution),bg="#f0f0f0",font=("Arial", 12, "bold"))
        self.bezier_res_label.pack(side=tk.LEFT)

        tk.Button(bezier_frame,text="+",command=self.increase_bezier_res,bg="#d4edda", width=3).pack(side=tk.RIGHT, padx=2)
        tk.Button(bezier_frame,text="-",command=self.decrease_bezier_res,bg="#f8d7da",width=3).pack(side=tk.RIGHT, padx=2)
        tk.Frame(control_frame,height=2,bg="#cccccc").pack(fill=tk.X, pady=10, padx=10)

        self.show_control = tk.BooleanVar(value=True)

        tk.Checkbutton(control_frame,text="Показывать контрольный полигон",variable=self.show_control,command=self.draw_surface,bg="#f0f0f0",wraplength=220).pack(anchor=tk.W, padx=10)

        self.show_steps = tk.BooleanVar(value=True)

        tk.Checkbutton(control_frame,text="Показывать промежуточные точки",variable=self.show_steps,command=self.draw_surface,bg="#f0f0f0",wraplength=220).pack(anchor=tk.W, padx=10)

        tk.Frame(control_frame,height=2,bg="#cccccc").pack(fill=tk.X, pady=10, padx=10)
        tk.Label(control_frame,text="Вращение поверхности:",bg="#f0f0f0",font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)

        rotate_frame = tk.Frame(control_frame,bg="#f0f0f0")
        rotate_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(rotate_frame,text="X+",command=lambda: self.rotate(0.1, 0),bg="#fff3cd",width=4).pack(side=tk.LEFT, padx=2)
        tk.Button(rotate_frame,text="X-",command=lambda: self.rotate(-0.1, 0),bg="#fff3cd",width=4).pack(side=tk.LEFT, padx=2)
        tk.Button(rotate_frame,text="Y+",command=lambda: self.rotate(0, 0.1),bg="#fff3cd",width=4).pack(side=tk.LEFT, padx=2)
        tk.Button(rotate_frame,text="Y-",command=lambda: self.rotate(0, -0.1),bg="#fff3cd",width=4).pack(side=tk.LEFT, padx=2)
        tk.Button(rotate_frame,text="Сброс",command=self.reset_rotation,bg="#f8d7da",width=5).pack(side=tk.LEFT, padx=2)

        self.stats_label = tk.Label(control_frame,text="Точек: 0",bg="#f0f0f0",font=("Arial", 9))
        self.stats_label.pack(anchor=tk.W, padx=10, pady=10)

        canvas_frame = tk.Frame(main_frame,bg="white",relief=tk.SUNKEN,bd=1)
        canvas_frame.pack(side=tk.RIGHT,fill=tk.BOTH,expand=True)

        self.canvas = tk.Canvas(canvas_frame,bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>",self.on_canvas_click)
        self.canvas.bind("<B1-Motion>",self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>",self.on_canvas_release)
        self.canvas.bind("<MouseWheel>",self.on_mouse_wheel)
        self.dragged_point = None
        self.last_mouse_pos = None

    def init_default_points(self):
        self.control_points = []
        self.curve_points = []
        self.subdivision_level = 0
        self.subdiv_label.config(text="0")

        if self.surface_type == "bezier":
            self.curve_points = [
                Point3D(-1.3, -0.7, 0),
                Point3D(0, 1.0, 0),
                Point3D(1.3, -0.7, 0)
            ]
        elif self.surface_type == "chaikin":
            self.curve_points = [
                Point3D(-1.4, -0.7, 0),
                Point3D(-0.6, 0.8, 0),
                Point3D(0.2, -0.8, 0),
                Point3D(1.2, 0.7, 0)
            ]
        else:
            self.control_points = self.create_surface(self.grid_size_x,self.grid_size_y)
        self.draw_surface()

    def create_surface(self, rows, cols):
        points = []
        for i in range(rows):
            row = []
            for j in range(cols):
                x = (i - (rows - 1) / 2) * 0.35
                y = (j - (cols - 1) / 2) * 0.35
                z = (
                    0.35 * math.sin(i * 0.7) *
                    math.cos(j * 0.7)
                )
                row.append(
                    Point3D(x, y, z)
                )
            points.append(row)
        return points

    def change_surface_type(self):
        self.surface_type = self.surface_var.get()
        self.init_default_points()

    def add_point(self):
        if self.surface_type == "doosabin":
            self.grid_size_x = min(10,self.grid_size_x + 1)
            self.grid_size_y = min(10,self.grid_size_y + 1)
            self.control_points = self.create_surface(self.grid_size_x,self.grid_size_y)

        else:
            x = random.uniform(-1.5, 1.5)
            y = random.uniform(-1.0, 1.0)

            self.curve_points.append(
                Point3D(x, y, 0)
            )
        self.draw_surface()

    def remove_point(self):
        if self.surface_type == "doosabin":

            if self.grid_size_x > 4:
                self.grid_size_x -= 1

            if self.grid_size_y > 4:
                self.grid_size_y -= 1

            self.control_points = self.create_surface(self.grid_size_x,self.grid_size_y)
        else:
            if len(self.curve_points) > 2:
                self.curve_points.pop()
        self.draw_surface()

    def de_casteljau(self, points, t):
        levels = [points.copy()]
        while len(levels[-1]) > 1:
            previous = levels[-1]
            new_level = []
            for i in range(len(previous) - 1):
                p1 = previous[i]
                p2 = previous[i + 1]

                point = (
                    p1 * (1 - t) +
                    p2 * t
                )
                new_level.append(point)
            levels.append(new_level)
        return levels

    def bezier_curve(self):
        result = []
        for i in range(self.bezier_resolution + 1):
            t = i / self.bezier_resolution
            levels = self.de_casteljau(self.curve_points,t)
            result.append(levels[-1][0])
        return result

    def change_t(self, value):
        self.bezier_t = float(value)
        self.draw_surface()

    def draw_bezier_curve(self, width, height):
        if len(self.curve_points) < 3:
            return
        if self.show_control.get():
            self.draw_polyline(self.curve_points,width,height,"#95a5a6",2,dash=(5, 3))

        curve = self.bezier_curve()
        self.draw_polyline(curve,width,height,"#1565c0",3)

        if self.show_steps.get():

            levels = self.de_casteljau(
                self.curve_points,
                self.bezier_t
            )

            colors = [
                "#e67e22",
                "#16a085",
                "#8e44ad",
                "#c0392b"
            ]

            for index, level in enumerate(levels[:-1]):
                color = colors[index % len(colors)]
                self.draw_polyline(level,width,height,color,2)

                for point in level:
                    self.draw_point(point,width,height,color,5)
            self.draw_point(levels[-1][0],width,height,"#d50000",7)
        self.draw_curve_control_points(width, height)

    def chaikin_subdivision(self, points):
        if len(points) < 2:
            return points
        new_points = [points[0]]
        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i + 1]

            q1 = (
                p1 * 0.75 +
                p2 * 0.25
            )

            q2 = (
                p1 * 0.25 +
                p2 * 0.75
            )
            new_points.append(q1)
            new_points.append(q2)
        new_points.append(points[-1])
        return new_points

    def chaikin_full(self):
        result = self.curve_points.copy()
        for _ in range(self.subdivision_level):
            result = self.chaikin_subdivision(result)
        return result

    def draw_chaikin_curve(self, width, height):
        if len(self.curve_points) < 2:
            return

        if self.show_control.get():
            self.draw_polyline(self.curve_points,width,height,"#95a5a6",2,dash=(5, 3))

        refined = self.chaikin_full()

        self.draw_polyline(refined,width,height,"#16834a",3)
        self.draw_curve_control_points(width, height)

        if self.show_steps.get():
            for point in refined:
                self.draw_point(point,width,height, "#16834a",3)

    def doosabin_subdivide(self, vertices):
        if not vertices or len(vertices) < 2:
            return vertices

        rows = len(vertices)
        cols = len(vertices[0])

        new_rows = rows * 2 - 1
        new_cols = cols * 2 - 1

        new_vertices = [
            [None for _ in range(new_cols)]
            for _ in range(new_rows)
        ]

        for i in range(rows):
            for j in range(cols):
                new_vertices[i * 2][j * 2] = (
                    vertices[i][j]
                )

        for i in range(rows):
            for j in range(cols - 1):

                p1 = vertices[i][j]
                p2 = vertices[i][j + 1]

                new_vertices[i * 2][j * 2 + 1] = (
                    p1 * 0.75 +
                    p2 * 0.25
                )

        for i in range(rows - 1):
            for j in range(cols):

                p1 = vertices[i][j]
                p2 = vertices[i + 1][j]

                new_vertices[i * 2 + 1][j * 2] = (
                    p1 * 0.75 +
                    p2 * 0.25
                )

        for i in range(rows - 1):
            for j in range(cols - 1):

                p00 = vertices[i][j]
                p01 = vertices[i][j + 1]
                p10 = vertices[i + 1][j]
                p11 = vertices[i + 1][j + 1]

                center = (
                    p00 + p01 + p10 + p11
                ) * 0.25
                new_vertices[i * 2 + 1][j * 2 + 1] = center

        result = []

        for row in new_vertices:
            new_row = []
            for point in row:
                if point is not None:
                    new_row.append(point)
                else:
                    new_row.append(
                        Point3D(0, 0, 0)
                    )
            result.append(new_row)
        return result

    def doosabin_subdivision_full(self):
        if not self.control_points:
            return []
        current = self.control_points
        for _ in range(self.subdivision_level):
            current = self.doosabin_subdivide(current)
        return current

    def draw_doosabin_surface(self, width, height):
        if not self.control_points:
            return
        vertices = self.doosabin_subdivision_full()
        if not vertices:
            return

        for i in range(len(vertices) - 1):
            for j in range(len(vertices[i]) - 1):
                p1 = vertices[i][j]
                p2 = vertices[i][j + 1]
                p3 = vertices[i + 1][j + 1]
                p4 = vertices[i + 1][j]

                proj1 = p1.project(width, height,self.angle_x,self.angle_y,self.scale)
                proj2 = p2.project(width, height,self.angle_x,self.angle_y,self.scale)
                proj3 = p3.project(width, height,self.angle_x,self.angle_y,self.scale)
                proj4 = p4.project(width, height,self.angle_x,self.angle_y,self.scale)
                if all(
                    p is not None
                    for p in [proj1, proj2, proj3, proj4]
                ):
                    avg_z = (
                        p1.z + p2.z +
                        p3.z + p4.z
                    ) / 4
                    color_value = int(
                        160 + avg_z * 80
                    )
                    color_value = max(
                        0,
                        min(255, color_value)
                    )
                    color = (
                        f"#{color_value:02x}"
                        f"{color_value:02x}ff"
                    )
                    self.canvas.create_polygon(proj1[0], proj1[1],proj2[0], proj2[1],proj3[0], proj3[1],proj4[0], proj4[1],fill=color,outline="#2980b9",width=1)

        if self.show_control.get():
            self.draw_control_grid(width,height)

        if self.show_steps.get():
            for row in vertices:
                for point in row:
                    self.draw_3d_point(point,width,height,"#27ae60")

    def draw_control_grid(self, width, height):
        if not self.control_points:
            return

        for i in range(len(self.control_points)):
            for j in range(len(self.control_points[i]) - 1):
                p1 = self.control_points[i][j]
                p2 = self.control_points[i][j + 1]

                proj1 = p1.project(width, height,self.angle_x,self.angle_y,self.scale)
                proj2 = p2.project(width, height,self.angle_x,self.angle_y,self.scale)

                if proj1 and proj2:
                    self.canvas.create_line(proj1[0], proj1[1],proj2[0], proj2[1],fill="#e67e22",width=2,dash=(4, 3))

        for j in range(len(self.control_points[0])):
            for i in range(len(self.control_points) - 1):
                p1 = self.control_points[i][j]
                p2 = self.control_points[i + 1][j]

                proj1 = p1.project(width, height, self.angle_x,self.angle_y,self.scale)
                proj2 = p2.project(width, height,self.angle_x,self.angle_y,self.scale)
                if proj1 and proj2:
                    self.canvas.create_line(proj1[0], proj1[1],proj2[0], proj2[1],fill="#e67e22",width=2,dash=(4, 3))

        for row in self.control_points:
            for point in row:
                self.draw_3d_point(point,width,height,"#c0392b")

    def draw_polyline(self,points,width,height,color,line_width=2,dash=None):
        if len(points) < 2:
            return
        projected = []
        for point in points:
            p = point.project(width,height,self.angle_x,self.angle_y,self.scale)
            if p is None:
                return
            projected.append(p)
        coords = []

        for x, y in projected:
            coords.extend([x, y])
        self.canvas.create_line(*coords,fill=color,width=line_width,dash=dash)

    def draw_point(
        self,point,width,height,color,radius=6):
        proj = point.project(width,height,self.angle_x,self.angle_y,self.scale)
        if proj is None:
            return
        x, y = proj
        self.canvas.create_oval(x - radius,y - radius,x + radius,y + radius,fill=color,outline="white",width=1)

    def draw_3d_point(
        self,point,width,height,color):
        self.draw_point(point,width,height,color,5)

    def draw_curve_control_points(self, width, height):
        for i, point in enumerate(self.curve_points):
            self.draw_point(point,width,height,"#c0392b",6)
            proj = point.project(width,height,self.angle_x,self.angle_y,self.scale)

            if proj:
                self.canvas.create_text(proj[0] + 12,proj[1] - 12,text=f"P{i}",fill="#222222",font=("Arial", 9))

    def draw_surface(self):
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        if width <= 10 or height <= 10:
            return

        self.canvas.create_rectangle(0, 0, width, height,fill="white",outline="")
        titles = {"bezier": "КВАДРАТИЧНАЯ КРИВАЯ БЕЗЬЕ","chaikin": "КРИВАЯ ЧАЙКИНА","doosabin": "ПОВЕРХНОСТЬ ДУ-САБИНА"}
        colors = {"bezier": "#2c3e50","chaikin": "#27ae60","doosabin": "#2980b9"}
        self.canvas.create_text(width // 2,25,text=titles[self.surface_type],font=("Arial", 16, "bold"),fill=colors[self.surface_type])

        if self.surface_type == "doosabin":
            total_points = sum(
                len(row)
                for row in self.control_points
            )
            info = (f"Сетка: {self.grid_size_x}x{self.grid_size_y} | "f"Разбиение: {self.subdivision_level}")

        else:
            total_points = len(self.curve_points)
            info = (f"Контрольных точек: {total_points} | "f"Разбиение: {self.subdivision_level}")

        self.canvas.create_text(width // 2,50,text=info,font=("Arial", 10),fill="black")
        self.points_label.config(text=str(total_points))
        self.stats_label.config(text=f"Точек: {total_points}")

        if self.surface_type == "bezier":
            self.draw_bezier_curve(width,height)

        elif self.surface_type == "chaikin":

            self.draw_chaikin_curve(
                width,
                height
            )

        elif self.surface_type == "doosabin":

            self.draw_doosabin_surface(
                width,height
            )
        self.canvas.create_text(width // 2,height - 20,text="Используйте колесико мыши для масштабирования",font=("Arial", 9),fill="#666666")

    def increase_subdivision(self):
        if self.subdivision_level < self.max_subdivisions:
            self.subdivision_level += 1
            self.subdiv_label.config(
                text=str(self.subdivision_level)
            )
            self.draw_surface()

    def decrease_subdivision(self):
        if self.subdivision_level > 0:
            self.subdivision_level -= 1
            self.subdiv_label.config(
                text=str(self.subdivision_level)
            )
            self.draw_surface()

    def increase_bezier_res(self):
        if self.bezier_resolution < 100:
            self.bezier_resolution += 5
            self.bezier_res_label.config(
                text=str(self.bezier_resolution)
            )
            self.draw_surface()

    def decrease_bezier_res(self):
        if self.bezier_resolution > 5:
            self.bezier_resolution -= 5
            self.bezier_res_label.config(
                text=str(self.bezier_resolution)
            )
            self.draw_surface()

    def rotate(self, dx, dy):
        self.angle_x += dx
        self.angle_y += dy
        self.draw_surface()

    def reset_rotation(self):
        self.angle_x = 0.5
        self.angle_y = 0.5
        self.scale = 200
        self.draw_surface()

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.scale *= 1.1
        else:
            self.scale *= 0.9

        self.scale = max(
            50,
            min(500, self.scale)
        )
        self.draw_surface()

    def on_canvas_click(self, event):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        min_dist = 20
        self.dragged_point = None
        if self.surface_type == "doosabin":

            points = [
                p
                for row in self.control_points
                for p in row
            ]

        else:
            points = self.curve_points
        for point in points:
            proj = point.project(width,height,self.angle_x,self.angle_y,self.scale)
            if proj:
                dist = math.hypot(proj[0] - event.x,proj[1] - event.y)

                if dist < min_dist:
                    min_dist = dist
                    self.dragged_point = point
                    self.last_mouse_pos = (event.x,event.y
                    )
        self.draw_surface()

    def on_canvas_drag(self, event):
        if self.dragged_point is None:
            return
        if self.last_mouse_pos is None:
            return

        dx = event.x - self.last_mouse_pos[0]
        dy = event.y - self.last_mouse_pos[1]

        factor = 4 / self.scale

        self.dragged_point.x += dx * factor
        self.dragged_point.y -= dy * factor

        self.last_mouse_pos = (event.x,event.y)
        self.draw_surface()

    def on_canvas_release(self, event):
        self.dragged_point = None
        self.last_mouse_pos = None

def main():
    root = tk.Tk()
    app = SurfaceVisualizer(root)
    root.mainloop()
if __name__ == "__main__":
    main()
