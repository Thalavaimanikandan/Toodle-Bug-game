import random

# Constants
SIZE = 20
ANT_BREED = 3
BUG_BREED = 8
BUG_DEATH = 3
INITIAL_ANTS = 100
INITIAL_BUGS = 5

# Directions: up, down, left, right
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class Creature:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.steps = 0
        self.moved = False

    def move(self, world):
        pass

    def breed(self, world):
        pass


class Ant(Creature):
    def __init__(self, x, y):
        super().__init__(x, y)

    def move(self, world):
        random.shuffle(DIRECTIONS)
        for dx, dy in DIRECTIONS:
            new_x, new_y = self.x + dx, self.y + dy
            if world.is_valid_move(new_x, new_y):
                if world.grid[new_x][new_y] is None:
                    world.grid[new_x][new_y] = Ant(new_x, new_y)
                    world.grid[new_x][new_y].steps = self.steps + 1
                    world.grid[new_x][new_y].moved = True
                    world.grid[self.x][self.y] = None
                    return
        self.moved = True  # If it doesn't move

    def breed(self, world):
        if self.steps >= ANT_BREED:
            random.shuffle(DIRECTIONS)
            for dx, dy in DIRECTIONS:
                new_x, new_y = self.x + dx, self.y + dy
                if world.is_valid_move(new_x, new_y) and world.grid[new_x][new_y] is None:
                    world.grid[new_x][new_y] = Ant(new_x, new_y)
                    self.steps = 0
                    return


class Bug(Creature):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.step_eat = 0

    def move(self, world):
        random.shuffle(DIRECTIONS)
        for dx, dy in DIRECTIONS:
            new_x, new_y = self.x + dx, self.y + dy
            if world.is_valid_move(new_x, new_y):
                target = world.grid[new_x][new_y]
                if isinstance(target, Ant):
                    world.grid[new_x][new_y] = Bug(new_x, new_y)
                    world.grid[new_x][new_y].steps = self.steps + 1
                    world.grid[new_x][new_y].step_eat = 0
                    world.grid[new_x][new_y].moved = True
                    world.grid[self.x][self.y] = None
                    return
        # If no ant was eaten, try moving to an empty space
        for dx, dy in DIRECTIONS:
            new_x, new_y = self.x + dx, self.y + dy
            if world.is_valid_move(new_x, new_y) and world.grid[new_x][new_y] is None:
                world.grid[new_x][new_y] = Bug(new_x, new_y)
                world.grid[new_x][new_y].steps = self.steps + 1
                world.grid[new_x][new_y].step_eat = self.step_eat + 1
                world.grid[new_x][new_y].moved = True
                world.grid[self.x][self.y] = None
                return
        self.step_eat += 1
        self.moved = True

    def breed(self, world):
        if self.steps >= BUG_BREED:
            random.shuffle(DIRECTIONS)
            for dx, dy in DIRECTIONS:
                new_x, new_y = self.x + dx, self.y + dy
                if world.is_valid_move(new_x, new_y) and world.grid[new_x][new_y] is None:
                    world.grid[new_x][new_y] = Bug(new_x, new_y)
                    self.steps = 0
                    return

    def is_starved(self):
        return self.step_eat >= BUG_DEATH


class World:
    def __init__(self):
        self.grid = [[None for _ in range(SIZE)] for _ in range(SIZE)]
        self.populate_world()

    def is_valid_move(self, x, y):
        return 0 <= x < SIZE and 0 <= y < SIZE

    def populate_world(self):
        count = 0
        while count < INITIAL_ANTS:
            x, y = random.randint(0, SIZE - 1), random.randint(0, SIZE - 1)
            if self.grid[x][y] is None:
                self.grid[x][y] = Ant(x, y)
                count += 1

        count = 0
        while count < INITIAL_BUGS:
            x, y = random.randint(0, SIZE - 1), random.randint(0, SIZE - 1)
            if self.grid[x][y] is None:
                self.grid[x][y] = Bug(x, y)
                count += 1

    def move_all(self):
        for i in range(SIZE):
            for j in range(SIZE):
                creature = self.grid[i][j]
                if creature and not creature.moved:
                    creature.x, creature.y = i, j  # Update position before moving
                    creature.move(self)

    def breed_all(self):
        for i in range(SIZE):
            for j in range(SIZE):
                creature = self.grid[i][j]
                if creature:
                    creature.x, creature.y = i, j
                    creature.breed(self)

    def kill_starved_bugs(self):
        for i in range(SIZE):
            for j in range(SIZE):
                creature = self.grid[i][j]
                if isinstance(creature, Bug) and creature.is_starved():
                    self.grid[i][j] = None

    def ant_to_bug_conversion(self):
        for i in range(SIZE):
            for j in range(SIZE):
                creature = self.grid[i][j]
                if isinstance(creature, Ant):
                    surrounded = True
                    for dx, dy in DIRECTIONS:
                        new_x, new_y = i + dx, j + dy
                        if not self.is_valid_move(new_x, new_y):
                            surrounded = False
                            break
                        neighbor = self.grid[new_x][new_y]
                        if not isinstance(neighbor, Ant):
                            surrounded = False
                            break
                    if surrounded:
                        self.grid[i][j] = Bug(i, j)

    def reset_moves(self):
        for i in range(SIZE):
            for j in range(SIZE):
                if self.grid[i][j]:
                    self.grid[i][j].moved = False

    def display(self):
        ant_count = 0
        bug_count = 0
        empty_count = 0

        for row in self.grid:
            for cell in row:
                if isinstance(cell, Ant):
                    print("0", end="")
                    ant_count += 1
                elif isinstance(cell, Bug):
                    print("X", end="")
                    bug_count += 1
                else:
                    print(".", end="")
                    empty_count += 1
            print()

        print(f"Ants: {ant_count}, Bugs: {bug_count}, Empty: {empty_count}")


def main():
    world = World()
    world.display()

    while True:
        input("Press Enter to simulate next step...")
        world.move_all()
        world.reset_moves()
        world.breed_all()
        world.kill_starved_bugs()
        world.ant_to_bug_conversion()
        world.display()


if __name__ == "__main__":
    main()
