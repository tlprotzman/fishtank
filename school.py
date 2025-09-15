import logging
import random
import itertools

import fish
import tank


class school:
    def __init__(self, tank):
        self.tank = tank
        self.all_fish = []
        self.rng = random.Random()
        self.school_target = (self.rng.uniform(0, tank.width), self.rng.uniform(0, tank.height))  # Target point for the school to move towards
        logging.debug(f"Created new school with target at {self.school_target}")

        self.target_weight = 0.02
        self.leader_weight = 0.05
        self.nearest_weight = 0.1
        self.nearest_count = 3
        self.spacing_weight = 10

        self.updates = 0

    def add_fish(self, is_leader=False):
        new_fish = fish.fish(is_leader)
        new_fish.x = self.rng.uniform(0, self.tank.width)
        new_fish.y = self.rng.uniform(0, self.tank.height)
        new_fish.set_velocity(self.rng.uniform(-1, 1), self.rng.uniform(-1, 1))
        self.all_fish.append(new_fish)

    def report(self):
        for i, f in enumerate(self.all_fish):
            logging.debug(f"Fish {i}: Position {f.get_position()}, Velocity {f.get_velocity()}")

    def update(self):
        leader_positions = [f.get_position() for f in self.all_fish if f.leader]
        leader_x = sum(pos[0] for pos in leader_positions) / len(leader_positions) if leader_positions else 0
        leader_y = sum(pos[1] for pos in leader_positions) / len(leader_positions) if leader_positions else 0

        for f in self.all_fish:
            if f.leader:
                x, y = f.get_position()
                to_target_dx = self.school_target[0] - x
                to_target_dy = self.school_target[1] - y
                magnitude = (to_target_dx**2 + to_target_dy**2)**0.5
                
                if magnitude != 0:
                    to_target_dx /= magnitude
                    to_target_dy /= magnitude
                # Nudge fish velocity towards the average velocity and towards the target
                dx = to_target_dx * self.target_weight
                dy = to_target_dy * self.target_weight
                f.nudge_velocity(dx, dy)
                
            else:
                # Nudge fish velocity towards the leader's position
                if leader_positions:
                    to_leader_dx = leader_x - f.get_position()[0]
                    to_leader_dy = leader_y - f.get_position()[1]
                    magnitude = (to_leader_dx**2 + to_leader_dy**2)**0.5
                    if magnitude != 0:
                        to_leader_dx /= magnitude
                        to_leader_dy /= magnitude
                    f.nudge_velocity(to_leader_dx * self.leader_weight, to_leader_dy * self.leader_weight)
                
            # Find the three nearest fish
            distances = []
            for other in self.all_fish:
                if other is not f:
                    ox, oy = other.get_position()
                    fx, fy = f.get_position()
                    dist_sq = (ox - fx)**2 + (oy - fy)**2
                    distances.append((dist_sq, other))
            distances.sort(key=lambda x: x[0])
            nearest = [d[1] for d in distances[:self.nearest_count]] 

            # Average the velocity of the nearest fish
            if nearest:
                avg_dx = sum(n.get_velocity()[0] for n in nearest) / len(nearest)
                avg_dy = sum(n.get_velocity()[1] for n in nearest) / len(nearest)
                # Normalize
                magnitude = (avg_dx**2 + avg_dy**2)**0.5
                if magnitude != 0:
                    avg_dx /= magnitude
                    avg_dy /= magnitude
                # Nudge fish velocity towards the average
                if f.leader:
                    avg_dx *= 0.05
                    avg_dy *= 0.05
                f.nudge_velocity(avg_dx * self.nearest_weight, avg_dy * self.nearest_weight)

                    

        self.repel()  # Apply repulsion between fish
        
        # Update positions of all fish
        for f in self.all_fish:
            f.update_position()
        self.updates += 1

        if (self.updates % 100) == 0:
            self.school_target = (self.rng.uniform(0, self.tank.width), self.rng.uniform(0, self.tank.height))
            logging.debug(f"School target moved to {self.school_target}")
        if (self.updates % 233) == 0:
            new_leader = self.rng.choice(self.all_fish)
            for f in self.all_fish:
                f.leader = False
            new_leader.leader = True


    def calculate_center_of_mass(self):
        if not self.all_fish:
            return (0, 0)
        
        total_x = sum(f.get_position()[0] for f in self.all_fish)
        total_y = sum(f.get_position()[1] for f in self.all_fish)
        count = len(self.all_fish)
        
        return (total_x / count, total_y / count)
    
    def calculate_average_velocity(self):
        if not self.all_fish:
            return (0, 0)
        
        total_dx = sum(f.get_velocity()[0] for f in self.all_fish)
        total_dy = sum(f.get_velocity()[1] for f in self.all_fish)
        count = len(self.all_fish)
        
        return (total_dx / count, total_dy / count)


    def repel(self):
        pairs = itertools.combinations(self.all_fish, 2)
        for f1, f2 in pairs:
            pos1 = f1.get_position()
            pos2 = f2.get_position()
            force_x, force_y = calculate_potential(pos1, pos2, self.spacing_weight)
            if not f1.leader:
                f1.nudge_velocity(-force_x, -force_y)
            if not f2.leader:            
                f2.nudge_velocity(force_x, force_y)


def calculate_potential(position_1, position_2, spacing_weight):
    """Calculate a simple repulsion potential between two positions."""
    dx = position_2[0] - position_1[0]
    dy = position_2[1] - position_1[1]
    distance_squared = dx * dx + dy * dy
    if distance_squared == 0:
        return (0, 0)  # Avoid division by zero
    force_magnitude = spacing_weight / distance_squared  # Simple inverse square law
    force_x = force_magnitude * (dx / (distance_squared**0.5))
    force_y = force_magnitude * (dy / (distance_squared**0.5))
    return (force_x, force_y)
    
    
