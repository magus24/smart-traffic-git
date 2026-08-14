class Lane:
    def __init__(self, name):
        self.name = name
        self.cars = 0
        self.persons = 0
        self.wait_time = 0
        self.has_emergency = False 

    def update(self, cars, emergency=False, persons=0):
        self.cars = cars
        self.persons = persons
        self.has_emergency = emergency

        if cars > 0:
            self.wait_time += 1
        else:
            self.wait_time = 0