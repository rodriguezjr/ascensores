from typing import Dict, List, Optional
from models.elevator import Elevator, Direction

class ElevatorController:
    """
    Controlador principal que gestiona la operación de múltiples ascensores,
    incluyendo solicitudes externas (desde pisos) e internas (desde dentro del ascensor).

    Implementa el patrón Singleton para garantizar un único punto de control.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ElevatorController, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance

    def initialize(self):
        """Inicializa el estado del controlador con valores predeterminados"""
        self.elevators = [Elevator(1), Elevator(2)]  # Dos ascensores
        self.floor_requests = {
            0: {'up': False, 'down': None},   # Planta baja (no tiene botón down)
            1: {'up': False, 'down': False},
            2: {'up': False, 'down': False},
            3: {'up': False, 'down': False},
            4: {'up': None, 'down': False}    # Último piso (no tiene botón up)
        }

    def request_elevator(self, floor: int, direction: Direction) -> bool:
        """
        Procesa una solicitud de ascensor desde un piso específico.

        Args:
            floor: Piso donde se solicitó el ascensor
            direction: Dirección solicitada (UP/DOWN)

        Returns:
            bool: True si la solicitud fue procesada, False si no era válida
        """
        # Validar solicitud
        if direction == Direction.UP and self.floor_requests[floor]['up'] is None:
            return False
        if direction == Direction.DOWN and self.floor_requests[floor]['down'] is None:
            return False

        # Registrar solicitud
        if direction == Direction.UP:
            self.floor_requests[floor]['up'] = True
        else:
            self.floor_requests[floor]['down'] = True

        # Asignar ascensor óptimo
        elevator = self._find_best_elevator(floor, direction)
        if elevator:
            elevator.add_destination(floor)
            return True
        return False

    def handle_internal_request(self, elevator_id: int, floor: int) -> bool:
        """
        Procesa una solicitud desde los botones internos de un ascensor.

        Args:
            elevator_id: ID del ascensor (0 o 1)
            floor: Piso destino solicitado

        Returns:
            bool: True si la solicitud fue válida y procesada
        """
        if 0 <= elevator_id < len(self.elevators):
            try:
                self.elevators[elevator_id].press_internal_button(floor)
                return True
            except ValueError:
                pass
        return False

    def _find_best_elevator(self, floor: int, direction: Direction) -> Optional[Elevator]:
        """
        Encuentra el ascensor más adecuado para atender una solicitud.

        Args:
            floor: Piso solicitado
            direction: Dirección solicitada

        Returns:
            Optional[Elevator]: El ascensor seleccionado o None si no hay disponibles
        """
        best_elevator = None
        min_score = float('inf')

        for elevator in self.elevators:
            current_floor = elevator.current_floor
            distance = abs(current_floor - floor)
            score = 0

            # Prioridad 1: Ascensor detenido en el mismo piso
            if elevator.direction == Direction.IDLE and current_floor == floor:
                return elevator

            # Prioridad 2: Ascensor moviéndose en la dirección correcta
            if elevator.direction == direction:
                if (direction == Direction.UP and current_floor <= floor) or \
                   (direction == Direction.DOWN and current_floor >= floor):
                    score = distance * 1  # Prioridad alta
                else:
                    score = distance * 3  # Prioridad media
            else:
                if elevator.direction == Direction.IDLE:
                    score = distance * 2  # Prioridad media-alta
                else:
                    score = distance * 4  # Prioridad baja

            # Ajustar score por cantidad de destinos pendientes
            score += len(elevator.destination_floors) * 2

            if score < min_score:
                min_score = score
                best_elevator = elevator

        return best_elevator

    def step(self):
        """
        Avanza la simulación un paso, moviendo todos los ascensores según su estado actual
        y procesando las llegadas a pisos destino.
        """
        for elevator in self.elevators:
            elevator.move()

            # Verificar si hay solicitudes en el piso actual
            if elevator.current_floor in elevator.destination_floors:
                self._process_arrival(elevator)

    def _process_arrival(self, elevator: Elevator):
        """
        Procesa la llegada de un ascensor a un piso destino.

        Args:
            elevator: Ascensor que llegó a su destino
        """
        floor = elevator.current_floor
        
        # Limpiar solicitud interna
        elevator.internal_buttons[floor] = False
        
        # Limpiar solicitud externa si existe
        if elevator.direction == Direction.UP and self.floor_requests[floor]['up']:
            self.floor_requests[floor]['up'] = False
        elif elevator.direction == Direction.DOWN and self.floor_requests[floor]['down']:
            self.floor_requests[floor]['down'] = False
        elif elevator.direction == Direction.IDLE:
            if self.floor_requests[floor]['up']:
                self.floor_requests[floor]['up'] = False
            elif self.floor_requests[floor]['down']:
                self.floor_requests[floor]['down'] = False

        # Eliminar el piso de los destinos
        if floor in elevator.destination_floors:
            elevator.destination_floors.remove(floor)

        # Actualizar estado del ascensor
        elevator.update_state()

    def get_status(self) -> Dict:
        """
        Devuelve el estado actual del sistema para visualización.

        Returns:
            Dict: Diccionario con el estado de todos los ascensores y solicitudes
        """
        return {
            'elevators': [{
                'id': e.id,
                'current_floor': e.current_floor,
                'direction': e.direction.name,
                'destinations': e.destination_floors,
                'internal_buttons': [k for k, v in e.internal_buttons.items() if v]
            } for e in self.elevators],
            'floor_requests': self.floor_requests
        }