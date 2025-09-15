import logging
import school

class tank:
    def __init__(self):
        self.width = 800
        self.height = 600
        self.schools = []

    def add_school(self, fish_count):
        new_school = school.school(self)
        for i in range(fish_count):
            is_leader = (i == 0)  # First fish is the leader
            new_school.add_fish(is_leader)
        self.schools.append(new_school)

    def update(self):
        for s in self.schools:
            s.update()

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    my_tank = tank()
    my_tank.add_school(10)  # Add a school with 10 fish
    for _ in range(100):  # Simulate 100 update cycles
        my_tank.update()
        my_tank.schools[0].report()  # Report the state of the first school