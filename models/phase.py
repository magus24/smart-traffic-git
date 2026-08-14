from config import *

class Phase:
    def __init__(self, name, lanes):
        self.name = name
        self.lanes = lanes
        self.green_time = MIN_GREEN_TIME

    def get_metrics(self):
        total_cars = sum(l.cars for l in self.lanes)
        total_wait = sum(l.wait_time for l in self.lanes)
        return total_cars, total_wait

    def calculate_priority(self):
        cars, wait = self.get_metrics()
        return WEIGHT_CARS * cars + WEIGHT_WAIT * wait

    def calculate_green_time(self):
        cars, wait = self.get_metrics()

        time = MIN_GREEN_TIME + (cars * 1.3 + wait * 0.3)

        return int(min(max(MIN_GREEN_TIME, time), MAX_GREEN_TIME))