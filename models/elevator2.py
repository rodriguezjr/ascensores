from enum import Enum, auto
from typing import Dict, List

class Direction(Enum):
    """
    Enumeración que representa las direcciones posibles del ascensor.
    
    Valores:
        UP: Movimiento hacia arriba (valor 1)
        DOWN: Movimiento hacia abajo (valor -1) 
        IDLE: Ascensor detenido (valor 0)
    """
    UP = 1
    DOWN = -1
    IDLE = 0

class ElevatorState:
    """Clase base abstracta para los estados del ascensor (patrón State)"""
    def move(self, elevator: 'Elevator') -> None:
        raise NotImplementedError
        
    def stop(self, elevator: 'Elevator') -> None:
        raise NotImplementedError

class MovingUpState(ElevatorState):
    """Estado cuando el ascensor está moviéndose hacia arriba"""
    def move(self, elevator: 'Elevator') -> None:
        elevator.current_floor += 1
        self._check_arrival(elevator)
        
    def stop(self, elevator: 'Elevator') -> None:
        elevator.state = IdleState()
        elevator.direction = Direction.IDLE
        
    def _check_arrival(self, elevator: 'Elevator') -> None:
        """Verifica si llegó a un piso destino mientras sube"""
        if elevator.current_floor in elevator.destination_floors:
            self._handle_arrival(elevator)
            
    def _handle_arrival(self, elevator: 'Elevator') -> None:
        """Acciones al llegar a un piso"""
        elevator.destination_floors.remove(elevator.current_floor)
        elevator.internal_buttons[elevator.current_floor] = False
        elevator.stop()

class MovingDownState(ElevatorState):
    """Estado cuando el ascensor está moviéndose hacia abajo"""
    def move(self, elevator: 'Elevator') -> None:
        elevator.current_floor -= 1
        self._check_arrival(elevator)
        
    def stop(self, elevator: 'Elevator') -> None:
        elevator.state = IdleState()
        elevator.direction = Direction.IDLE
        
    def _check_arrival(self, elevator: 'Elevator') -> None:
        """Verifica si llegó a un piso destino mientras baja"""
        if elevator.current_floor in elevator.destination_floors:
            self._handle_arrival(elevator)
            
    def _handle_arrival(self, elevator: 'Elevator') -> None:
        """Acciones al llegar a un piso"""
        elevator.destination_floors.remove(elevator.current_floor)
        elevator.internal_buttons[elevator.current_floor] = False
        elevator.stop()

class IdleState(ElevatorState):
    """Estado cuando el ascensor está detenido"""
    def move(self, elevator: 'Elevator') -> None:
        if elevator.destination_floors:
            next_floor = elevator.destination_floors[0]
            if next_floor > elevator.current_floor:
                elevator.state = MovingUpState()
                elevator.direction = Direction.UP
            else:
                elevator.state = MovingDownState()
                elevator.direction = Direction.DOWN
            elevator.move()
            
    def stop(self, elevator: 'Elevator') -> None:
        pass  # Ya está detenido

class Elevator:
    """
    Clase que representa un ascensor con botones internos y lógica de movimiento.
    
    Args:
        id: Identificador único del ascensor
        total_floors: Número total de pisos en el edificio (default: 5)
    """
    def __init__(self, id: int, total_floors: int = 5):
        self.id = id
        self.current_floor = 0
        self.direction = Direction.IDLE
        self.state = IdleState()
        self.destination_floors: List[int] = []
        self.internal_buttons: Dict[int, bool] = {floor: False for floor in range(total_floors)}
        self.door_open = False
        
    def press_internal_button(self, floor: int) -> None:
        """
        Registra una solicitud desde los botones internos del ascensor.
        
        Args:
            floor: Piso destino solicitado (0-based)
            
        Raises:
            ValueError: Si el piso está fuera de rango
        """
        if not 0 <= floor < len(self.internal_buttons):
            raise ValueError(f"Piso {floor} no válido. Rango permitido: 0-{len(self.internal_buttons)-1}")
            
        if not self.internal_buttons[floor]:
            self.internal_buttons[floor] = True
            self.add_destination(floor)
            
    def add_destination(self, floor: int) -> None:
        """
        Añade un piso a la lista de destinos, evitando duplicados.
        
        Args:
            floor: Piso destino a añadir
        """
        if floor not in self.destination_floors:
            self.destination_floors.append(floor)
            # Ordena los destinos según la dirección actual
            if self.direction == Direction.UP:
                self.destination_floors.sort()
            elif self.direction == Direction.DOWN:
                self.destination_floors.sort(reverse=True)
                
    def move(self) -> None:
        """Delega el movimiento al estado actual"""
        self.state.move(self)
        
    def stop(self) -> None:
        """Delega la detención al estado actual"""
        self.state.stop(self)
        
    def update_state(self) -> None:
        """Actualiza el estado basado en los destinos pendientes"""
        if not self.destination_floors:
            self.state = IdleState()
            self.direction = Direction.IDLE
        else:
            next_floor = self.destination_floors[0]
            if next_floor > self.current_floor:
                self.state = MovingUpState()
                self.direction = Direction.UP
            else:
                self.state = MovingDownState()
                self.direction = Direction.DOWN

    def __repr__(self) -> str:
        return (f"Elevator(id={self.id}, floor={self.current_floor}, "
                f"direction={self.direction.name}, "
                f"destinations={self.destination_floors})")z