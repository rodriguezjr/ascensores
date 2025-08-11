import tkinter as tk
from tkinter import ttk
from controllers.elevator_controller import ElevatorController
from views.elevator_view import ElevatorView
from models.elevator import Direction
from typing import Dict, Any
import time

class ElevatorSystemApp:
    def __init__(self, root):
        """
        Clase principal que coordina el sistema de control de ascensores.
        
        Args:
            root: Ventana principal de Tkinter
        """
        self.root = root
        self.controller = ElevatorController()
        self.simulation_running = False
        self.simulation_speed = 1000  # ms entre pasos
        self.last_update_time = 0
        
        # Configurar la vista
        self.view = ElevatorView(root, floor_count=5, elevator_count=2)
        
        # Configurar callbacks
        self.view.set_callbacks(
            request_callback=self.handle_external_request,
            internal_request_callback=self.handle_internal_request,
            step_callback=self.step_simulation
        )
        
        # Configurar eventos
        self.root.bind('<space>', lambda _: self.toggle_simulation())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Actualizar vista inicial
        self.update_view()
        
        # Iniciar loop de actualización
        self.update_loop()

    def handle_external_request(self, floor: int, direction: Direction):
        """
        Maneja solicitudes de ascensor desde los pisos.
        
        Args:
            floor: Piso donde se solicitó el ascensor
            direction: Dirección solicitada (UP/DOWN)
        """
        self.controller.request_elevator(floor, direction)
        self.update_view()

    def handle_internal_request(self, elevator_id: int, floor: int):
        """
        Maneja solicitudes desde los botones internos del ascensor.
        
        Args:
            elevator_id: ID del ascensor (0 o 1)
            floor: Piso destino solicitado
            
        Returns:
            bool: True si la solicitud fue procesada correctamente
        """
        success = self.controller.handle_internal_request(elevator_id, floor)
        if success:
            self.update_view()
        return success

    def toggle_simulation(self):
        """Inicia o detiene la simulación automática"""
        self.simulation_running = not self.simulation_running
        if self.simulation_running:
            self.view.step_btn.config(text="Detener Simulación")
        else:
            self.view.step_btn.config(text="Iniciar Simulación")

    def step_simulation(self):
        """Avanza la simulación un paso"""
        self.controller.step()
        self.update_view()

    def update_view(self):
        """Actualiza toda la interfaz gráfica"""
        # Obtener estado actual del controlador
        status = self.controller.get_status()
        
        # Actualizar posiciones de los ascensores
        for elevator in status['elevators']:
            self.view.update_elevator_position(
                elevator['id'] - 1,  # Convertir a 0-based
                elevator['current_floor'],
                Direction[elevator['direction']]
            )
            
            # Actualizar estado de botones internos
            for floor in range(self.view.floor_count):
                is_active = floor in elevator['internal_buttons']
                self.view.update_button_state(elevator['id'] - 1, floor, is_active)
        
        # Actualizar panel de estado
        status_text = self._generate_status_text(status)
        self.view.update_status(status_text)
        
        # Actualizar tiempo de última actualización
        self.last_update_time = time.time()

    def _generate_status_text(self, status: Dict[str, Any]) -> str:
        """
        Genera texto descriptivo del estado del sistema.
        
        Args:
            status: Diccionario con el estado del controlador
            
        Returns:
            str: Texto formateado para mostrar en la UI
        """
        text = []
        for elevator in status['elevators']:
            text.append(
                f"Ascensor {elevator['id']}: Piso {elevator['current_floor']} "
                f"({elevator['direction']}) → Destinos: {elevator['destinations']}"
            )
        
        # Añadir estado de la simulación
        text.append("\nSimulación: " + ("EN EJECUCIÓN" if self.simulation_running else "DETENIDA"))
        #text.append(f"Velocidad: {self.simulation_speed}ms/paso")
        
        return "\n".join(text)

    def update_loop(self):
        """Bucle principal para actualización automática"""
        if self.simulation_running:
            current_time = time.time()
            if (current_time - self.last_update_time) * 1000 >= self.simulation_speed:
                self.step_simulation()
        
        self.root.after(100, self.update_loop)

    def on_close(self):
        """Manejador para el cierre de la aplicación"""
        self.simulation_running = False
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ElevatorSystemApp(root)
    
    # Configuración de la ventana principal
    root.geometry("900x600")
    root.minsize(800, 500)
    
    # Estilo para la ventana
    style = ttk.Style()
    style.configure('TFrame', background='#f0f0f0')
    style.configure('TLabel', background='#f0f0f0')
    
    root.mainloop()