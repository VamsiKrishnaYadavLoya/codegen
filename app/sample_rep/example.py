def calculate_area(radius):
    pi = 3.14159
    return pi * radius * radius

class Circle:
    def __init__(self, r):
        self.radius = r
    def area(self):
        return 3.14159 * self.radius * self.radius
