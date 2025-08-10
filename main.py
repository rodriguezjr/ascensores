from controllers.elevator_controller import ElevatorController
from views.elevator_view import ElevatorView
import tkinter as tk
from tkinter import ttk
from models.elevator import Direction
from typing import List

class ElevatorSystemApp:
    def __init__(self, root):
        self.root = root
        self.controller = ElevatorController()
        self.simulation_running = False
        self.simulation_speed = 800  # ms entre pasos
        
        # Configurar la vista
        self.view = ElevatorView(root, floor_count=5, elevator_count=2)
        
        # Configurar los callbacks
        self.view.set_callbacks(
            request_callback=self.handle_request,
            start_simulation_callback=self.toggle_simulation,
            change_speed_callback=self.change_simulation_speed
        )
        
        # Actualizar la vista inicial
        self.update_view()
    
    def toggle_simulation(self):
        """Inicia/detiene la simulación automática"""
        self.simulation_running = not self.simulation_running
        if self.simulation_running:
            self.run_simulation_step()
    
    def run_simulation_step(self):
        """Ejecuta un paso de simulación y programa el siguiente"""
        if self.simulation_running:
            self.step_simulation()
            self.root.after(self.simulation_speed, self.run_simulation_step)
    
    def change_simulation_speed(self, speed: int):
        """Cambia la velocidad de la simulación"""
        self.simulation_speed = max(100, min(3000, speed))  # Limitar entre 100ms y 3s
    
    def handle_request(self, floor: int, direction: Direction):
        """Maneja una solicitud de ascensor"""
        self.controller.request_elevator(floor, direction)
        self.update_view()
    
    def step_simulation(self):
        """Avanza la simulación un paso"""
        self.controller.step()
        self.update_view()
    
    def update_view(self):
        """Actualiza toda la vista"""
        # Actualizar posiciones de los ascensores con sus destinos
        for i, elevator in enumerate(self.controller.elevators, start=1):
            self.view.update_elevator_position(
                i, 
                elevator.current_floor, 
                elevator.direction,
                elevator.destination_floors
            )
        
        # Actualizar estadísticas
        stats = self.get_stats_text()
        self.view.update_stats(stats)
    
    def get_stats_text(self):
        """Genera el texto de estadísticas"""
        stats = []
        for i, elevator in enumerate(self.controller.elevators, start=1):
            stats.append(f"Ascensor {i}:")
            stats.append(f"  • Piso: {elevator.current_floor}")
            stats.append(f"  • Dirección: {elevator.direction.name}")
            stats.append(f"  • Destinos: {elevator.destination_floors}")
            stats.append("")
        
        # Estado de la simulación
        status = "EN EJECUCIÓN" if self.simulation_running else "DETENIDA"
        stats.append(f"Simulación: {status}")
        stats.append(f"Velocidad: {self.simulation_speed}ms/paso")
        
        return "\n".join(stats)

if __name__ == "__main__":
    root = tk.Tk()
    app = ElevatorSystemApp(root)
    root.mainloop()