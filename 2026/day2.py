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

    def compute_longest(self) -> int:
        """
        Optimal config is rvbgyo (consume all rs first, then vs then bs and so on...)
        Simple counting yields:
        6*(number of rs+number of vs + ... + number of os - 5(this is because of the 5 jumps)) + 5*5 = 6N-5 where N is the program length
        """
        return 6 * len(self.program) - 5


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

    test_bot = Robot(waypoints="roygbv", position=0, program="vrvbvg")
    print("Test bot with program vrvbvg", test_bot.compute_longest())
    test_bot = Robot(waypoints="roygbv", position=0, program="groovyyoyo")
    print("Test bot with program groovyyoyo", test_bot.compute_longest())
    test_bot = Robot(waypoints="roygbv", position=0, program="roygbvroygbvroygbv")
    print("Test bot with program roygbvroygbvroygbv", test_bot.compute_longest())

    rob = Robot(waypoints="roygbv", position=0, program=program)
    print("Part 2: ", rob.compute_longest())
