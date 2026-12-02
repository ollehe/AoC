class Robot:
    waypoints: str
    position: int
    program: str
    length: int

    def __init__(self, waypoints: str, position: int, program: str):
        self.waypoints = waypoints
        self.position = position
        self.program = program
        self.length = len(waypoints)

    def find_next(self, color: str) -> int:
        """
        Finds the next position and returns the number of steps taken
        """
        not_found: bool = True
        steps: int = 0
        while not_found:
            steps += 1
            self.position += 1
            self.position %= self.length
            if self.waypoints[self.position] == color:
                return steps

    def run_program(self) -> int:
        total_number_of_steps: int = 0
        for next_color in self.program:
            total_number_of_steps += self.find_next(next_color)

        return total_number_of_steps


if __name__ == "__main__":
    test_bot = Robot(waypoints="roygbv", position=0, program="roygbv")
    print("Test bot with program roygbv", test_bot.run_program())
    test_bot = Robot(waypoints="roygbv", position=0, program="vbgyor")
    print("Test bot with program vbgyor", test_bot.run_program())
    test_bot = Robot(waypoints="roygbv", position=0, program="vvvvvv")
    print("Test bot with program vvvvvv", test_bot.run_program())

    program: str = ""
    with open("input.txt") as f:
        program = f.readline().strip()

    rob = Robot(waypoints="roygbv", position=0, program=program)
    print("Part 1: ", rob.run_program())
