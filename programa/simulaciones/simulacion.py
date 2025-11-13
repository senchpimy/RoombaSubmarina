import tkinter as tk
import math
import random

CANVAS_WIDTH = 600
CANVAS_HEIGHT = 500
ROOMBA_SIZE = 16
ROOMBA_SPEED = 6          # Velocidad de movimiento ligeramente reducida
SIMULATION_SPEED_MS = 10

COLOR_BACKGROUND = "#FFFFFF"
COLOR_CLEANED = "#D6EAF8"
COLOR_ROOMBA = "#F39C12"
COLOR_ROOMBA_OUTLINE = "#E67E22"

MODE_MAPPING = 0
MODE_GOTO_CORNER = 1
MODE_CLEANING = 2
MODE_DONE = 3

DIR_RIGHT, DIR_DOWN, DIR_LEFT, DIR_UP = 0, 1, 2, 3


class Roomba:
    def __init__(self, canvas):
        self.canvas = canvas
        self.size = ROOMBA_SIZE
        self.speed = ROOMBA_SPEED

        self.x = random.uniform(
            ROOMBA_SIZE / 2, CANVAS_WIDTH - ROOMBA_SIZE / 2)
        self.y = random.uniform(
            ROOMBA_SIZE / 2, CANVAS_HEIGHT - ROOMBA_SIZE / 2)
        self.old_x = self.x
        self.old_y = self.y
        self.direction = DIR_UP

        self.mode = MODE_MAPPING
        self.mapping_state_found_wall = False

        self.map = {'min_x': float('inf'), 'max_x': float('-inf'),
                    'min_y': float('inf'), 'max_y': float('-inf')}
        self.start_pos = None
        self.steps_since_mapping_start = 0
        self.cleaning_initialized = False

        self.id = self.canvas.create_oval(
            0, 0, 0, 0, fill=COLOR_ROOMBA, outline=COLOR_ROOMBA_OUTLINE, width=2)
        self.draw()

    def is_wall_in_front(self):
        next_x, next_y = self.get_next_position()
        return not (self.size/2 < next_x < CANVAS_WIDTH - self.size/2 and
                    self.size/2 < next_y < CANVAS_HEIGHT - self.size/2)

    def is_wall_on_right(self):
        right_dir = (self.direction + 1) % 4
        dx, dy = self.get_dx_dy(right_dir)
        check_x, check_y = self.x + dx * self.size, self.y + dy * self.size
        return not (self.size/2 < check_x < CANVAS_WIDTH - self.size/2 and
                    self.size/2 < check_y < CANVAS_HEIGHT - self.size/2)

    def move(self):
        if self.mode == MODE_MAPPING:
            self.mapping_behavior()
        elif self.mode == MODE_GOTO_CORNER:
            self.goto_corner_behavior()
        elif self.mode == MODE_CLEANING:
            self.cleaning_behavior()

    def mapping_behavior(self):
        if not self.mapping_state_found_wall:
            if self.is_wall_in_front():
                self.mapping_state_found_wall = True
                self.start_pos = (self.x, self.y)
            else:
                self.step_forward()
        else:
            if not self.is_wall_on_right():
                self.direction = (self.direction + 1) % 4
            while self.is_wall_in_front():
                self.direction = (self.direction - 1 + 4) % 4
            self.step_forward()
            self.map.update({
                'min_x': min(self.map['min_x'], self.x), 'max_x': max(self.map['max_x'], self.x),
                'min_y': min(self.map['min_y'], self.y), 'max_y': max(self.map['max_y'], self.y)
            })
            self.steps_since_mapping_start += 1
            dist_to_start = math.hypot(
                self.x - self.start_pos[0], self.y - self.start_pos[1])
            if dist_to_start < self.size * 2 and self.steps_since_mapping_start > 100:
                width = self.map['max_x'] - self.map['min_x']
                height = self.map['max_y'] - self.map['min_y']
                print(f"Mapeo completado. Área recorrida: Ancho={
                      width:.2f}, Alto={height:.2f}")
                self.mode = MODE_GOTO_CORNER

    def goto_corner_behavior(self):
        """Fase 1.5: Moverse a la esquina superior izquierda del mapa."""
        target_x = self.map['min_x']
        target_y = self.map['min_y']

        dist_to_target = math.hypot(self.x - target_x, self.y - target_y)

        if dist_to_target < self.speed:
            print("Esquina alcanzada. Iniciando limpieza sistemática.")
            self.x, self.y = target_x, target_y  # Ajuste final a la posición exacta
            self.mode = MODE_CLEANING
            return

        # Moverse primero en el eje X, luego en el Y
        if abs(self.x - target_x) > self.speed / 2:
            self.direction = DIR_LEFT if self.x > target_x else DIR_RIGHT
        elif abs(self.y - target_y) > self.speed / 2:
            self.direction = DIR_UP if self.y > target_y else DIR_DOWN

        self.step_forward()

    def cleaning_behavior(self):
        """Fase 2: Ejecuta el patrón de cortadora de césped."""
        if not self.cleaning_initialized:
            self.target_x = self.map['max_x']
            self.is_sweeping_right = True
            self.cleaning_initialized = True

        if self.is_sweeping_right:
            self.x += self.speed
            if self.x >= self.target_x:
                self.y += self.size
                self.is_sweeping_right = False
                self.target_x = self.map['min_x']
        else:
            self.x -= self.speed
            if self.x <= self.target_x:
                self.y += self.size
                self.is_sweeping_right = True
                self.target_x = self.map['max_x']

        if self.y > self.map['max_y']:
            print("Limpieza completada.")
            self.mode = MODE_DONE

    def step_forward(self):
        self.old_x, self.old_y = self.x, self.y
        dx, dy = self.get_dx_dy(self.direction)
        self.x += dx * self.speed
        self.y += dy * self.speed

    def get_next_position(self):
        dx, dy = self.get_dx_dy(self.direction)
        return self.x + dx * self.speed, self.y + dy * self.speed

    def get_dx_dy(self, direction):
        if direction == DIR_RIGHT:
            return 1, 0
        if direction == DIR_DOWN:
            return 0, 1
        if direction == DIR_LEFT:
            return -1, 0
        if direction == DIR_UP:
            return 0, -1
        return 0, 0

    def draw(self):
        self.canvas.create_line(self.old_x, self.old_y, self.x, self.y,
                                fill=COLOR_CLEANED, width=self.size, capstyle=tk.ROUND)
        self.canvas.coords(self.id, self.x - self.size / 2, self.y -
                           self.size / 2, self.x + self.size / 2, self.y + self.size / 2)
        self.canvas.tag_raise(self.id)


class RoombaSimulation:
    def __init__(self, master):
        self.master = master
        self.master.title("Simulador de Roomba v6.2 (Mapeo y Planificación)")
        self.is_running = False
        self.setup_gui()
        self.reset_simulation()

    def setup_gui(self):
        control_frame = tk.Frame(self.master, pady=10)
        control_frame.pack(side=tk.TOP, fill=tk.X)
        self.start_button = tk.Button(
            control_frame, text="Iniciar Simulación", command=self.start_simulation)
        self.start_button.pack(side=tk.LEFT, padx=10)
        self.reset_button = tk.Button(
            control_frame, text="Reiniciar", command=self.reset_simulation)
        self.reset_button.pack(side=tk.LEFT, padx=10)
        self.status_label = tk.Label(
            control_frame, text="Listo para empezar.", font=("Arial", 12))
        self.status_label.pack(side=tk.RIGHT, padx=20)
        self.canvas = tk.Canvas(
            self.master, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg=COLOR_BACKGROUND)
        self.canvas.pack(padx=10, pady=10)

    def start_simulation(self):
        if not self.is_running:
            self.is_running = True
            self.start_button.config(state=tk.DISABLED, text="Simulando...")
            self.update()

    def reset_simulation(self):
        self.is_running = False
        self.start_button.config(state=tk.NORMAL, text="Iniciar Simulación")
        self.canvas.delete("all")
        self.roomba = Roomba(self.canvas)
        self.update_status("Listo. Pulsa Iniciar para comenzar.")

    def update(self):
        if not self.is_running or self.roomba.mode == MODE_DONE:
            if self.roomba.mode == MODE_DONE:
                self.update_status("¡Limpieza completada!")
            return

        self.roomba.move()
        self.roomba.draw()

        # Actualiza el texto de estado según la fase actual del robot
        current_mode = self.roomba.mode
        if current_mode == MODE_MAPPING:
            status_text = "Fase 1a: Buscando la pared..." if not self.roomba.mapping_state_found_wall else "Fase 1b: Mapeando bordes..."
        elif current_mode == MODE_GOTO_CORNER:
            status_text = "Fase 1.5: Yendo a la esquina para limpiar..."
        elif current_mode == MODE_CLEANING:
            status_text = "Fase 2: Ejecutando limpieza sistemática."
        else:
            status_text = "¡Limpieza completada!"
        self.update_status(status_text)

        self.master.after(SIMULATION_SPEED_MS, self.update)

    def update_status(self, text):
        self.status_label.config(text=text)


def main():
    root = tk.Tk()
    app = RoombaSimulation(root)
    root.mainloop()


if __name__ == "__main__":
    main()
