import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional, Dict, List
from models.elevator import Direction

class ElevatorView:
    def __init__(self, root, floor_count: int = 5, elevator_count: int = 2):
        """
        Inicializa la interfaz gráfica del sistema de ascensores con botones internos.

        Args:
            root: Ventana principal de Tkinter
            floor_count: Número total de pisos (default: 5)
            elevator_count: Número de ascensores (default: 2)
        """
        self.root = root
        self.root.title("Sistema de Ascensores con Botones Internos")
        self.floor_count = floor_count
        self.elevator_count = elevator_count
        
        # Callbacks
        self._request_callback = None
        self._internal_request_callback = None
        self._step_callback = None
        
        # Estado de la UI
        self.elevator_panels = {}
        self.floor_buttons = {i: {'up': None, 'down': None} for i in range(floor_count)}
        self.elevator_floor_labels = {}
        
        # Configuración de estilos
        self._setup_styles()
        
        # Creación de widgets
        self._create_widgets()

    def _setup_styles(self):
        """Configura los estilos visuales para los componentes"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Estilo para botones normales
        style.configure('TButton', padding=5, font=('Helvetica', 9))
        
        # Estilo para botones activos
        style.map('Active.TButton',
                 foreground=[('pressed', 'white'), ('active', 'white')],
                 background=[('pressed', '#4CAF50'), ('active', '#45a049')])
        
        # Estilo para paneles de ascensor
        style.configure('Elevator.TFrame', background='#f0f0f0', relief='sunken')

    def _create_widgets(self):
        """Crea todos los componentes de la interfaz"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Panel del edificio
        building_frame = ttk.LabelFrame(main_frame, text="Edificio", padding="10")
        building_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Panel de control
        control_frame = ttk.LabelFrame(main_frame, text="Control", padding="10")
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Crear los componentes
        self._create_building_view(building_frame)
        self._create_control_panel(control_frame)
        self._create_elevator_panels(building_frame)

    def _create_building_view(self, parent_frame):
        """Crea la representación visual del edificio"""
        # Configurar grid
        for i in range(self.elevator_count + 2):  # +2 para piso y botones externos
            parent_frame.columnconfigure(i, weight=1)
        
        # Encabezados
        ttk.Label(parent_frame, text="Piso").grid(row=0, column=0, sticky='w')
        for i in range(self.elevator_count):
            ttk.Label(parent_frame, text=f"Ascensor {i+1}").grid(row=0, column=i+1)
        ttk.Label(parent_frame, text="Llamadas").grid(row=0, column=self.elevator_count+1)
        
        # Crear filas para cada piso (de arriba a abajo)
        for floor in range(self.floor_count - 1, -1, -1):
            self._create_floor_row(parent_frame, floor)

    def _create_floor_row(self, parent_frame, floor: int):
        """Crea una fila representando un piso del edificio"""
        row = self.floor_count - floor
        
        # Etiqueta del piso
        ttk.Label(parent_frame, text=f"Piso {floor}").grid(
            row=row, column=0, sticky='w', padx=5, pady=2)
        
        # Indicadores de posición del ascensor
        for elevator_id in range(self.elevator_count):
            lbl = ttk.Label(parent_frame, text="", width=8, relief='sunken')
            lbl.grid(row=row, column=elevator_id+1, padx=5, pady=2)
            if elevator_id not in self.elevator_floor_labels:
                self.elevator_floor_labels[elevator_id] = []
            self.elevator_floor_labels[elevator_id].append(lbl)
        
        # Botones de llamada externos
        btn_frame = ttk.Frame(parent_frame)
        btn_frame.grid(row=row, column=self.elevator_count+1, padx=5, pady=2)
        
        if floor == 0:  # Planta baja - solo subir
            up_btn = ttk.Button(btn_frame, text="↑", 
                               command=lambda f=floor: self._request_elevator(f, Direction.UP))
            up_btn.pack()
            self.floor_buttons[floor]['up'] = up_btn
        elif floor == self.floor_count - 1:  # Último piso - solo bajar
            down_btn = ttk.Button(btn_frame, text="↓", 
                                 command=lambda f=floor: self._request_elevator(f, Direction.DOWN))
            down_btn.pack()
            self.floor_buttons[floor]['down'] = down_btn
        else:  # Pisos intermedios - ambos botones
            up_btn = ttk.Button(btn_frame, text="↑", 
                               command=lambda f=floor: self._request_elevator(f, Direction.UP))
            down_btn = ttk.Button(btn_frame, text="↓", 
                                 command=lambda f=floor: self._request_elevator(f, Direction.DOWN))
            up_btn.pack()
            down_btn.pack()
            self.floor_buttons[floor]['up'] = up_btn
            self.floor_buttons[floor]['down'] = down_btn

    def _create_elevator_panels(self, parent_frame):
        """Crea los paneles de control internos para cada ascensor"""
        for elevator_id in range(self.elevator_count):
            panel = ttk.LabelFrame(
                parent_frame, 
                text=f"Panel Ascensor {elevator_id+1}", 
                style='Elevator.TFrame'
            )
            panel.grid(
                row=self.floor_count + 1, 
                column=elevator_id+1, 
                padx=10, 
                pady=10, 
                sticky='nsew'
            )
            
            # Botones internos para cada piso
            for floor in range(self.floor_count - 1, -1, -1):
                btn = ttk.Button(
                    panel,
                    text=f"{floor}",
                    command=lambda f=floor, e=elevator_id: self._handle_internal_request(e, f)
                )
                btn.pack(fill=tk.X, pady=2)
                
                # Registrar referencia al botón
                if elevator_id not in self.elevator_panels:
                    self.elevator_panels[elevator_id] = {'buttons': {}}
                self.elevator_panels[elevator_id]['buttons'][floor] = btn

    def _create_control_panel(self, parent_frame):
        """Crea el panel de control con botones de operación"""
        # Botón para avanzar simulación
        self.step_btn = ttk.Button(
            parent_frame,
            text="Avanzar Simulación",
            command=self._on_step_button_click
        )
        self.step_btn.pack(pady=10, fill=tk.X)
        
        # Panel de estado
        status_frame = ttk.LabelFrame(parent_frame, text="Estado", padding="10")
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        self.status_label = ttk.Label(
            status_frame,
            text="Simulación lista",
            wraplength=200
        )
        self.status_label.pack()

    def set_callbacks(self, 
                    request_callback: Callable,
                    internal_request_callback: Callable,
                    step_callback: Callable):
        """
        Establece los callbacks para comunicación con el controlador.

        Args:
            request_callback: Función para solicitudes externas (piso/dirección)
            internal_request_callback: Función para solicitudes internas (ascensor/piso)
            step_callback: Función para avanzar la simulación
        """
        self._request_callback = request_callback
        self._internal_request_callback = internal_request_callback
        self._step_callback = step_callback

    def _request_elevator(self, floor: int, direction: Direction):
        """Manejador para solicitudes externas de ascensor"""
        if self._request_callback:
            self._request_callback(floor, direction)
            # Resaltar botón presionado
            btn = self.floor_buttons[floor]['up'] if direction == Direction.UP else self.floor_buttons[floor]['down']
            btn.state(['pressed'])
            self.root.after(300, lambda: btn.state(['!pressed']))

    def _handle_internal_request(self, elevator_id: int, floor: int):
        """Manejador para solicitudes desde los botones internos"""
        if self._internal_request_callback:
            success = self._internal_request_callback(elevator_id, floor)
            if success:
                # Resaltar botón presionado
                btn = self.elevator_panels[elevator_id]['buttons'][floor]
                btn.state(['pressed'])
                self.root.after(300, lambda: btn.state(['!pressed']))
            else:
                messagebox.showerror("Error", f"Piso {floor} no válido para este ascensor")

    def _on_step_button_click(self):
        """Manejador para el botón de avanzar simulación"""
        if self._step_callback:
            self._step_callback()

    def update_elevator_position(self, elevator_id: int, floor: int, direction: Direction):
        """Actualiza la posición visual de un ascensor"""
        if elevator_id in self.elevator_floor_labels:
            # Limpiar todos los labels de este ascensor
            for lbl in self.elevator_floor_labels[elevator_id]:
                lbl.config(text="", background="SystemButtonFace")
            
            # Actualizar posición actual
            if 0 <= floor < self.floor_count:
                arrow = {
                    Direction.UP: "↑",
                    Direction.DOWN: "↓",
                    Direction.IDLE: "■"
                }.get(direction, "■")
                
                lbl = self.elevator_floor_labels[elevator_id][self.floor_count - 1 - floor]
                lbl.config(
                    text=f"{arrow} {floor}",
                    background="#4CAF50" if direction == Direction.IDLE else "#2196F3"
                )

    def update_button_state(self, elevator_id: int, floor: int, active: bool):
        """Actualiza el estado visual de un botón interno"""
        if (elevator_id in self.elevator_panels and 
            floor in self.elevator_panels[elevator_id]['buttons']):
            btn = self.elevator_panels[elevator_id]['buttons'][floor]
            style = 'Active.TButton' if active else 'TButton'
            btn.config(style=style)

    def update_status(self, status_text: str):
        """Actualiza el panel de estado"""
        self.status_label.config(text=status_text)

    def show_arrival_notification(self, elevator_id: int, floor: int):
        """Muestra una notificación visual al llegar a un piso"""
        if elevator_id in self.elevator_floor_labels and 0 <= floor < self.floor_count:
            lbl = self.elevator_floor_labels[elevator_id][self.floor_count - 1 - floor]
            original_bg = lbl.cget("background")
            
            # Animación de parpadeo
            for _ in range(3):
                lbl.config(background="#FFEB3B")
                self.root.update()
                self.root.after(200)
                lbl.config(background=original_bg)
                self.root.after(200)