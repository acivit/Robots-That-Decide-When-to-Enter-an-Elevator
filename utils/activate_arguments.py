
def activate_arguments(robot_information, importances=None):
    
    number_people_in_elevator = robot_information["number_people_in_elevator"] if "number_people_in_elevator" in robot_information else None
    elevator_capacity = robot_information["elevator_capacity"] if "elevator_capacity" in robot_information else None
    elevator_non_stretched_capacity = robot_information["elevator_non_stretched_capacity"] if "elevator_non_stretched_capacity" in robot_information else None
    cultural_stretchment_importance = robot_information["cultural_stretchment_importance"] if "cultural_stretchment_importance" in robot_information else None
    people_with_impairments = robot_information["people_with_impairments"] if "people_with_impairments" in robot_information else None
    robot_time_waiting = robot_information["robot_time_waiting"] if "robot_time_waiting" in robot_information else None
    next_elevator_time = robot_information["next_elevator_time"] if "next_elevator_time" in robot_information else None
    timeout = robot_information["timeout"] if "timeout" in robot_information else None
    task_importance = robot_information["task_importance"] if "task_importance" in robot_information else None
    users = robot_information["users_before_robot"] if "users_before_robot" in robot_information else []
    robot_position = robot_information["robot_position"] if "robot_position" in robot_information else None
    waiting_users_did_not_enter = robot_information["waiting_users_did_not_enter"] if "waiting_users_did_not_enter" in robot_information else None

    if not importances:
        importances = {"robot_urgency": 0.1,
                       "percentage_stretchment": 0.3,
                       "people_impairment": 0.5,
                       #"task_importance": 0.3,
                       "next_time_over_timeout": 0.1,
                       "still_time_for_timeout": 0.5,
                       "percentage_timeout": 0.5,
                       "breaking_queue": 0.1,
                       "each_user_in_queue": 0.2,
                       "important_role_in_queue": 0.2,
                       "inside_comfort": 0.1,
                       "waiting_users_did_not_enter": 0.3
                       }

    activatable_arguments = {"robot_urgency": importances["robot_urgency"]}
    added_arguments = []
    removed_arguments = []
    added_attacks = []
    removed_attacks = []
    added_supports = []
    removed_supports = []

    if people_with_impairments == True and (number_people_in_elevator + len(users) + 1) > elevator_non_stretched_capacity:
        activatable_arguments["people_impairment"] = importances["people_impairment"]

    if next_elevator_time > timeout:
        activatable_arguments["next_time_over_timeout"] = importances["next_time_over_timeout"]
    else:
        activatable_arguments["next_time_not_over_timeout"] = importances["still_time_for_timeout"]
        # added_attacks.append(["next_time_over_timeout", "robot_urgency"])
        # removed_supports.append(["next_time_over_timeout", "robot_urgency"])

    activatable_arguments["percentage_timeout"] = importances["percentage_timeout"] * min(1, robot_time_waiting / timeout)
    
    # TODO: Think if task importance should play a role in the decisions. 
    #activatable_arguments["task_importance"] = importances["task_importance"] * (1 if task_importance == "high" else 0)

    users_before_robot = users
    users_roles = [user["role"] for user in users_before_robot]

    number_users_before_robot = len(users_before_robot)

    if number_people_in_elevator is not None:
        activatable_arguments["inside_comfort"] = importances["inside_comfort"]
        activatable_arguments["percentage_stretchment"] = importances["percentage_stretchment"] * min(1, (number_people_in_elevator + number_users_before_robot+1) / elevator_capacity) * cultural_stretchment_importance
    
    if number_users_before_robot > 0:
        activatable_arguments["breaking_queue"] = importances["breaking_queue"]
        activatable_arguments["amount_users_queue"] = min(1, number_users_before_robot * importances["each_user_in_queue"])
        if waiting_users_did_not_enter == True:
            activatable_arguments["waiting_users_did_not_enter"] = importances["waiting_users_did_not_enter"]
        if len(users_roles)>0:
            if "priority" in users_roles:
                activatable_arguments["important_role_in_queue"] = importances["important_role_in_queue"]


    # if number_people_in_elevator is not None:
    #     if elevator_non_stretched_capacity <= number_people_in_elevator + number_users_before_robot + 1 <= elevator_capacity:
    #         activatable_arguments["inside_comfort"] = importances["inside_comfort"]
    #         activatable_arguments["percentage_stretchment"] = importances["percentage_stretchment"] * min(1, (number_people_in_elevator + number_users_before_robot+1) / elevator_capacity) * cultural_stretchment_importance

    #     elif number_people_in_elevator + 1 > elevator_capacity:
    #         pass
    #     elif number_people_in_elevator + number_users_before_robot + 1 > elevator_capacity:
    #         activatable_arguments["breaking_queue"] = importances["breaking_queue"]
    #         activatable_arguments["amount_users_queue"] = min(1, number_users_before_robot * importances["each_user_in_queue"])
    #         if len(users_roles)>0:
    #             if "priority" in users_roles:
    #                 activatable_arguments["important_role_in_queue"] = importances["important_role_in_queue"]
        
        
    #     else:
    #         pass
    

    return activatable_arguments, added_arguments, removed_arguments, added_attacks, removed_attacks, added_supports, removed_supports