from models.elevator import Elevator, Direction
from typing import List, Optional

class ElevatorController:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ElevatorController, cls).__new__(cls)
            cls._instance.initialize()
        return cls._instance
    
    def initialize(self):
        self.elevators = [Elevator(1), Elevator(2)]
        self.floor_requests = {
            0: {'up': False, 'down': None},   # Planta baja
            1: {'up': False, 'down': False},
            2: {'up': False, 'down': False},
            3: {'up': False, 'down': False},
            4: {'up': None, 'down': False}    # Último piso
        }
    
    def request_elevator(self, floor: int, direction: Direction):
        """Registra una solicitud de ascensor"""
        # Validar que el botón existe en este piso
        if direction == Direction.UP and self.floor_requests[floor]['up'] is None:
            return
        if direction == Direction.DOWN and self.floor_requests[floor]['down'] is None:
            return
        
        print(f"\nNueva solicitud: Piso {floor}, Dirección {direction.name}")
        
        # Registrar la solicitud
        if direction == Direction.UP:
            self.floor_requests[floor]['up'] = True
        else:
            self.floor_requests[floor]['down'] = True
        
        # Encontrar el mejor ascensor
        elevator = self._find_best_elevator(floor, direction)
        
        if elevator:
            print(f"Asignando al Ascensor {elevator.id}")
            elevator.add_destination(floor)
        else:
            print("No se encontró un ascensor disponible")
    
    def _find_best_elevator(self, floor: int, direction: Direction) -> Optional[Elevator]:
        """Encuentra el mejor ascensor para atender una solicitud"""
        best_elevator = None
        min_score = float('inf')
        
        for elevator in self.elevators:
            current_floor = elevator.current_floor
            distance = abs(current_floor - floor)
            score = 0
            
            # Prioridad 1: Ascensores que están detenidos y en el mismo piso
            if elevator.direction == Direction.IDLE and current_floor == floor:
                return elevator
            
            # Prioridad 2: Ascensores que están yendo en la dirección correcta
            if elevator.direction == direction:
                if (direction == Direction.UP and current_floor <= floor) or \
                   (direction == Direction.DOWN and current_floor >= floor):
                    score = distance * 1  # Prioridad alta
                else:
                    score = distance * 3  # Prioridad media
            else:
                if elevator.direction == Direction.IDLE:
                    score = distance * 2  # Prioridad media alta
                else:
                    score = distance * 4  # Prioridad baja
            
            # Ajustar score según destinos pendientes
            score += len(elevator.destination_floors) * 2
            
            print(f"Ascensor {elevator.id} - Piso: {current_floor} - Dirección: {elevator.direction.name} - Score: {score}")
            
            if score < min_score:
                min_score = score
                best_elevator = elevator
        
        return best_elevator
    
    def step(self):
        """Avanza la simulación un paso"""
        print("\n--- Paso de Simulación ---")
        
        for elevator in self.elevators:
            print(f"\nAscensor {elevator.id} en piso {elevator.current_floor}")
            
            if elevator.destination_floors:
                next_floor = elevator.destination_floors[0]
                print(f"Destino: piso {next_floor}")
                
                # Mover el ascensor
                if elevator.current_floor < next_floor:
                    elevator.current_floor += 1
                    elevator.direction = Direction.UP
                    print(f"Subiendo al piso {elevator.current_floor}")
                elif elevator.current_floor > next_floor:
                    elevator.current_floor -= 1
                    elevator.direction = Direction.DOWN
                    print(f"Bajando al piso {elevator.current_floor}")
                
                # Verificar si llegó al piso destino
                if elevator.current_floor == next_floor:
                    print(f"¡Ascensor {elevator.id} llegó al piso {next_floor}!")
                    elevator.destination_floors.pop(0)
                    self._check_floor_requests(elevator)
            else:
                elevator.direction = Direction.IDLE
                print("Ascensor en espera")
    
    def _check_floor_requests(self, elevator: Elevator):
        """Verifica si hay solicitudes en el piso actual"""
        floor = elevator.current_floor
        
        # Verificar solicitudes en la dirección actual
        if elevator.direction == Direction.UP and self.floor_requests[floor]['up']:
            print(f"Recogiendo solicitud de SUBIR en piso {floor}")
            self.floor_requests[floor]['up'] = False
        elif elevator.direction == Direction.DOWN and self.floor_requests[floor]['down']:
            print(f"Recogiendo solicitud de BAJAR en piso {floor}")
            self.floor_requests[floor]['down'] = False
        elif elevator.direction == Direction.IDLE:
            # Si está detenido, verificar ambas direcciones
            if self.floor_requests[floor]['up']:
                print(f"Recogiendo solicitud de SUBIR en piso {floor}")
                self.floor_requests[floor]['up'] = False
            elif self.floor_requests[floor]['down']:
                print(f"Recogiendo solicitud de BAJAR en piso {floor}")
                self.floor_requests[floor]['down'] = False