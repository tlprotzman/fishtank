import logging
import math

class fish:
    def __init__(self, is_leader=False):
        self.x = 0
        self.y = 0
        self.dx = 0
        self.dy = 0
        self.speed = 1.0
        self.leader = is_leader

    def get_position(self):
        return (self.x, self.y)
    
    def get_velocity(self):
        return (self.dx, self.dy)
    
    def get_angle(self):
        return math.atan2(self.dy, self.dx)
    
    def set_velocity(self, dx, dy):
        self.dx = dx
        self.dy = dy

    def nudge_velocity(self, ndx, ndy):
        self.dx += ndx
        self.dy += ndy
        # Limit speed
        speed = (self.dx**2 + self.dy**2)**0.5
        if speed > self.speed:
            self.dx = (self.dx / speed) * self.speed
            self.dy = (self.dy / speed) * self.speed
        

    def update_position(self):
        self.x += self.dx
        self.y += self.dy