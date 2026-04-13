import numpy as np
import random

def robot_task_importance():
    """
    Generate a random task importance for the robot. The task importance can be either "high" or "low".
    """
    return random.choice(["high", "low"])

def open_door(full_capacity=10):
    """
    Generate a door state for the environment. The door can be in one of four states:
    0: Elevator empty
    1: Elevator with enough space for the robot without moving anyone
    2: Elevator busy but robot fits if there is space
    3: Elevator full
    """
    # Generate a door state
    door_state = np.random.randint(0, full_capacity)
    people_with_disabilities = None
    people_with_disabilities = random.choice([True, False])
    return door_state, people_with_disabilities


def time_waiting(max_time_waiting = 1000):
    """
    Generate a random time for the robot to wait before attempting to enter the elevator.
    The time is generated from a normal distribution with a mean of 5 seconds and a standard deviation of 2 seconds.
    The time is clipped to be between 0 and 10 seconds.
    """
    time_waiting = np.random.uniform(0, max_time_waiting)
    return time_waiting



def robot_timeout(min_timeout=300, max_timeout=1000):
    """
    Generate a random timeout for the robot to wait before RUSHING up on entering the elevator."""
    return random.uniform(min_timeout, max_timeout)


def user_waiting():
    """
    Generate random user"""
    
    urgency_persona = random.choice(["urgent", "not_urgent"])
    does_not_care_about_stretching = random.choice([True, False])
    role_persona = random.choice(["priority", "passager"])

    return urgency_persona, role_persona, does_not_care_about_stretching


def generate_users(max_users=5):

    """
    Generate a random number of users in the elevator, between 0 and 10.
    Each user can have a random urgency persona (urgent or not urgent) and a random role persona (priority or passenger).
    """
    num_users = np.random.randint(0, max_users + 1)
    users = []
    for _ in range(num_users):
        urgency_persona, role_persona, does_not_care_about_stretching = user_waiting()
        users.append({"urgency_persona": urgency_persona, "role": role_persona, "does_not_care_about_stretching": does_not_care_about_stretching})

    possible_positions = list(range(num_users + 1))  # Possible positions for the robot in the queue
    robot_position_in_queue = random.randint(0, num_users)  # Robot can be anywhere in the queue, including at the end
    possible_positions.remove(robot_position_in_queue)  # Remove the robot's position from the possible positions for users
    for i, user in enumerate(users):
        user_position = random.choice(possible_positions)  # Assign a position in the queue to each user
        users[i]["position_in_queue"] = user_position  # Assign a position in the queue to each user
        possible_positions.remove(user_position)  # Remove the assigned position from the possible positions
    return users, robot_position_in_queue


def order(agents):

    """
    Assign the order of arrival of each agent and therefore their turn in the elevator. The order is generated randomly for each agent.
    Args:
        agents (list): A list of agents in the elevator.
    """
    order = list(range(len(agents)))
    random.shuffle(order)
    return order


def task_urgency():

    """
    Generate a random task urgency for the robot. The task urgency can be either "urgent" or "not urgent".
    """
    return random.choice(["urgent", "not_urgent"])


