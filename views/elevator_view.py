import tkinter as tk
from tkinter import ttk, Scale
from typing import Callable, Optional, List
from models.elevator import Direction

class ElevatorView:
    def __init__(self, root, floor_count: int, elevator_count: int):
        self.root = root
        self.root.title("Sistema de Ascensores - Ruta Completa")
        self.floor_count = floor_count
        self.elevator_count = elevator_count
        
        # Callbacks
        self._request_callback = None
        self._start_simulation_callback = None
        self._change_speed_callback = None
        
        # Estado de rutas
        self.elevator_routes = {i+1: [] for i in range(elevator_count)}
        self.elevator_directions = {i+1: Direction.IDLE for i in range(elevator_count)}
        
        # Configuración de estilo
        self._setup_styles()
        
        # Inicializar estructuras de visualización
        self.elevator_labels = {i+1: [] for i in range(elevator_count)}
        self.floor_buttons = {i: {'up': None, 'down': None} for i in range(floor_count)}
        
        # Crear interfaz
        self._create_widgets()

    def _setup_styles(self):
        """Configura estilos visuales para la interfaz"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configurar colores base
        style.configure('TFrame', background='#f5f5f5')
        style.configure('TLabel', background='#f5f5f5', font=('Helvetica', 9))
        style.configure('TButton', padding=5, font=('Helvetica', 9))
        style.configure('Title.TLabel', font=('Helvetica', 10, 'bold'))
        
        # Estilos para los indicadores de piso
        style.configure('Floor.TLabel', 
                      background='#FFFFFF',
                      foreground='#000000',
                      relief='sunken',
                      width=10,
                      anchor='center',
                      font=('Helvetica', 9))
        
        style.configure('CurrentFloor.TLabel', 
                      background='#4CAF50',
                      foreground='#FFFFFF')
        
        style.configure('ActiveRoute.TLabel',
                      background='#FFC107',
                      foreground='#000000')
        
        style.configure('FutureRoute.TLabel',
                      background='#FFE082',
                      foreground='#000000')

    def _create_widgets(self):
        """Crea todos los componentes de la interfaz"""
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Crear vista del edificio
        self._create_building_frame()
        
        # Crear panel de control
        self._create_control_frame()

    def _create_building_frame(self):
        """Crea la representación visual del edificio"""
        self.building_frame = ttk.LabelFrame(self.main_frame, text="Edificio", padding="10")
        self.building_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Configurar grid
        for i in range(self.elevator_count + 2):  # +2 para piso y botones
            self.building_frame.columnconfigure(i, weight=1)
        
        # Encabezados
        ttk.Label(self.building_frame, text="Piso", style='Title.TLabel').grid(row=0, column=0, sticky='w')
        for i in range(self.elevator_count):
            ttk.Label(self.building_frame, text=f"Ascensor {i+1}", style='Title.TLabel').grid(row=0, column=i+1)
        ttk.Label(self.building_frame, text="Llamadas", style='Title.TLabel').grid(row=0, column=self.elevator_count+1)
        
        # Crear filas para cada piso (de arriba abajo)
        for floor in range(self.floor_count-1, -1, -1):
            self._create_floor_row(floor)

    def _create_floor_row(self, floor: int):
        """Crea una fila representando un piso del edificio"""
        row = self.floor_count - floor
        
        # Etiqueta del piso
        ttk.Label(self.building_frame, text=f"Piso {floor}").grid(
            row=row, column=0, sticky='w', padx=5, pady=2)
        
        # Indicadores de ascensor
        for elevator_id in range(1, self.elevator_count+1):
            lbl = ttk.Label(self.building_frame, style='Floor.TLabel')
            lbl.grid(row=row, column=elevator_id, padx=5, pady=2, sticky='nsew')
            self.elevator_labels[elevator_id].append(lbl)
        
        # Botones de llamada
        btn_frame = ttk.Frame(self.building_frame)
        btn_frame.grid(row=row, column=self.elevator_count+1, padx=5, pady=2)
        
        if floor == 0:  # Planta baja - solo subir
            up_btn = ttk.Button(btn_frame, text="↑ Subir", 
                               command=lambda f=floor: self._request_elevator(f, Direction.UP))
            up_btn.pack(fill=tk.X)
            self.floor_buttons[floor]['up'] = up_btn
        elif floor == self.floor_count-1:  # Último piso - solo bajar
            down_btn = ttk.Button(btn_frame, text="↓ Bajar", 
                                command=lambda f=floor: self._request_elevator(f, Direction.DOWN))
            down_btn.pack(fill=tk.X)
            self.floor_buttons[floor]['down'] = down_btn
        else:  # Pisos intermedios - ambos botones
            up_btn = ttk.Button(btn_frame, text="↑ Subir", 
                               command=lambda f=floor: self._request_elevator(f, Direction.UP))
            down_btn = ttk.Button(btn_frame, text="↓ Bajar", 
                                command=lambda f=floor: self._request_elevator(f, Direction.DOWN))
            up_btn.pack(fill=tk.X)
            down_btn.pack(fill=tk.X)
            self.floor_buttons[floor]['up'] = up_btn
            self.floor_buttons[floor]['down'] = down_btn

    def _create_control_frame(self):
        """Crea el panel de control con botones y ajustes"""
        self.control_frame = ttk.LabelFrame(self.main_frame, text="Control", padding="10")
        self.control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)
        
        # Botón de inicio/detención
        self.simulation_button = ttk.Button(
            self.control_frame, 
            text="▶ Iniciar Simulación",
            command=self._on_simulation_button_click,
            width=20
        )
        self.simulation_button.pack(pady=10)
        
        # Control de velocidad
        speed_frame = ttk.Frame(self.control_frame)
        speed_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(speed_frame, text="Velocidad:").pack(anchor='w')
        self.speed_slider = Scale(
            speed_frame,
            from_=100,
            to=3000,
            orient=tk.HORIZONTAL,
            command=lambda v: self._change_speed(int(float(v)))
        )
        self.speed_slider.set(800)
        self.speed_slider.pack(fill=tk.X)
        
        # Indicador de velocidad
        self.speed_label = ttk.Label(speed_frame, text="800 ms/paso")
        self.speed_label.pack()
        
        # Panel de información
        info_frame = ttk.LabelFrame(self.control_frame, text="Leyenda", padding="10")
        info_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(info_frame, text="Verde: Piso actual").pack(anchor='w')
        ttk.Label(info_frame, text="Amarillo: Ruta activa").pack(anchor='w')
        ttk.Label(info_frame, text="Amarillo claro: Ruta futura").pack(anchor='w')
        ttk.Label(info_frame, text="Blanco: No en ruta").pack(anchor='w')
        
        # Estadísticas
        stats_frame = ttk.LabelFrame(self.control_frame, text="Estadísticas", padding="10")
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        self.stats_label = ttk.Label(
            stats_frame, 
            text="Simulación detenida", 
            wraplength=200,
            justify=tk.LEFT
        )
        self.stats_label.pack(fill=tk.BOTH, expand=True)

    def _request_elevator(self, floor: int, direction: Direction):
        """Manejador para solicitudes de ascensor"""
        if self._request_callback:
            # Resaltar botón presionado
            btn = self.floor_buttons[floor]['up'] if direction == Direction.UP else self.floor_buttons[floor]['down']
            if btn:
                btn.state(['pressed'])
                self.root.after(300, lambda: btn.state(['!pressed']))
            
            self._request_callback(floor, direction)

    def _on_simulation_button_click(self):
        """Manejador para el botón de simulación"""
        if self._start_simulation_callback:
            self._start_simulation_callback()
            # Cambiar texto del botón
            if self.simulation_button.cget("text").startswith("▶"):
                self.simulation_button.config(text="⏸ Detener Simulación")
            else:
                self.simulation_button.config(text="▶ Iniciar Simulación")

    def _change_speed(self, speed: int):
        """Manejador para cambiar la velocidad"""
        self.speed_label.config(text=f"{speed} ms/paso")
        if self._change_speed_callback:
            self._change_speed_callback(speed)

    def set_callbacks(self, request_callback: Callable, start_simulation_callback: Callable, change_speed_callback: Callable):
        """Establece las funciones de callback"""
        self._request_callback = request_callback
        self._start_simulation_callback = start_simulation_callback
        self._change_speed_callback = change_speed_callback

    def update_elevator_position(self, elevator_id: int, floor: int, direction: Direction, destinations: List[int]):
        """Actualiza la posición mostrando la ruta completa"""
        if elevator_id not in self.elevator_labels or floor < 0 or floor >= self.floor_count:
            return
        
        # Almacenar estado actual
        self.elevator_directions[elevator_id] = direction
        self.elevator_routes[elevator_id] = self._calculate_route(floor, direction, destinations)
        
        # Actualizar todos los indicadores de este ascensor
        for display_floor in range(self.floor_count):
            lbl = self.elevator_labels[elevator_id][display_floor]
            actual_floor = self.floor_count - 1 - display_floor
            lbl_text, lbl_style = self._get_floor_display(elevator_id, actual_floor, floor, direction)
            
            lbl.config(text=lbl_text)
            
            # Aplicar el estilo correspondiente
            if lbl_style == 'current':
                lbl.config(style='CurrentFloor.TLabel')
            elif lbl_style == 'active_route':
                lbl.config(style='ActiveRoute.TLabel')
            elif lbl_style == 'future_route':
                lbl.config(style='FutureRoute.TLabel')
            else:
                lbl.config(style='Floor.TLabel')
        
        # Animación de llegada si está en un piso destino
        if floor in destinations:
            self._animate_arrival(self.elevator_labels[elevator_id][self.floor_count - 1 - floor])

    def _calculate_route(self, current_floor: int, direction: Direction, destinations: List[int]) -> List[int]:
        """Calcula la ruta completa que seguirá el ascensor"""
        if not destinations:
            return []
            
        sorted_dest = sorted(destinations)
        route = []
        
        if direction == Direction.UP:
            # Subir hasta el piso más alto solicitado
            route = list(range(current_floor, sorted_dest[-1] + 1))
            # Si hay pisos más bajos, bajar después
            if len(sorted_dest) > 1:
                route += list(range(sorted_dest[-1], sorted_dest[0] - 1, -1))
        elif direction == Direction.DOWN:
            # Bajar hasta el piso más bajo solicitado
            route = list(range(current_floor, sorted_dest[0] - 1, -1))
            # Si hay pisos más altos, subir después
            if len(sorted_dest) > 1:
                route += list(range(sorted_dest[0], sorted_dest[-1] + 1))
        
        return route

    def _get_floor_display(self, elevator_id: int, floor: int, current_floor: int, direction: Direction) -> tuple:
        """Determina qué mostrar en cada indicador de piso"""
        arrow = {
            Direction.UP: "↑",
            Direction.DOWN: "↓",
            Direction.IDLE: "■"
        }.get(direction, "■")
        
        # Piso actual
        if floor == current_floor:
            return f"{arrow} {floor}", 'current'
        
        # Pisos en la ruta
        if floor in self.elevator_routes[elevator_id]:
            idx_current = self.elevator_routes[elevator_id].index(current_floor)
            idx_floor = self.elevator_routes[elevator_id].index(floor)
            
            if ((direction == Direction.UP and floor > current_floor) or 
                (direction == Direction.DOWN and floor < current_floor)) and idx_floor > idx_current:
                return f"{arrow} {floor}", 'active_route'  # Ruta activa
            return f"{floor}", 'future_route'  # Ruta futura
        
        # Piso normal
        return f"{floor}", 'normal'

    def _animate_arrival(self, label):
        """Animación cuando un ascensor llega a un piso"""
        original_style = label.cget("style")
        for i in range(3):
            # Parpadeo amarillo
            self.root.after(200 * i, lambda: label.config(style='ActiveRoute.TLabel'))
            # Volver al estilo original
            self.root.after(200 * i + 100, lambda: label.config(style=original_style))

    def update_stats(self, stats: str):
        """Actualiza las estadísticas mostradas"""
        self.stats_label.config(text=stats)

    def highlight_button(self, floor: int, direction: Direction, active: bool = True):
        """Resalta un botón de llamada"""
        btn = self.floor_buttons[floor]['up'] if direction == Direction.UP else self.floor_buttons[floor]['down']
        if btn:
            btn.state(['pressed' if active else '!pressed'])