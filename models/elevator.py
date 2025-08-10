# models/elevator.py
from abc import ABC, abstractmethod
from enum import Enum

class Direction(Enum):
    UP = 1
    DOWN = -1
    IDLE = 0

class ElevatorState(ABC):
    @abstractmethod
    def move(self):
        pass

    @abstractmethod
    def stop(self):
        pass

class MovingUpState(ElevatorState):
    def move(self):
        print("Moving up")
    
    def stop(self):
        print("Stopping while moving up")

class MovingDownState(ElevatorState):
    def move(self):
        print("Moving down")
    
    def stop(self):
        print("Stopping while moving down")

class IdleState(ElevatorState):
    def move(self):
        print("Starting to move from idle")
    
    def stop(self):
        print("Already idle")

class Elevator:
    def __init__(self, id: int):
        self.id = id
        self.current_floor = 0
        self.destination_floors = []  # Esta lista ya existe
        self.direction = Direction.IDLE
        self.door_open = False
    
    def move(self):
        self.state.move()
    
    def stop(self):
        self.state.stop()
    
    def add_destination(self, floor: int):
        if floor not in self.destination_floors:
            self.destination_floors.append(floor)
            self.destination_floors.sort()
    
    def update_state(self):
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