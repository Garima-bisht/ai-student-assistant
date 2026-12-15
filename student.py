class Student:

    def __init__(self, name, cgpa):
        self.name = name
        self.cgpa = cgpa

    def display(self):
        return f"{self.name}: {self.cgpa}"
    