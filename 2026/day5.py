class FancyMicrowave:
    cook_time: int
    number_of_presses: int

    def __init__(self, cook_time: int, number_of_presses: int):
        self.cook_time = cook_time
        self.number_of_presses = number_of_presses

    def append(self, a: int):
        self.cook_time = self.cook_time * 10 + a

    def multiply(self, a: int):
        self.cook_time *= a

    def divide(self, a: int):
        self.cook_time //= a

    def replace_by(self, a: int, b: int):
        new: int = 0
        while self.cook_time > 0:
            replaced = b if self.cook_time % 10 == a else self.cook_time % 10
            new = new * 10 + replaced
            self.cook_time //= 10
        self.cook_time = new

    def octal(self):
        self.cook_time = int(oct(self.cook_time)[2:])

    def backspace(self):
        self.cook_time //= 10
