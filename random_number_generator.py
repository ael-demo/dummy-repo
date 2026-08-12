"""Simple random number generator demo script."""
import random


def generate_random_number(minimum=1, maximum=100):
    """Return a random integer between minimum and maximum, inclusive."""
    return random.randint(minimum, maximum)


if __name__ == '__main__':
    print(generate_random_number())
