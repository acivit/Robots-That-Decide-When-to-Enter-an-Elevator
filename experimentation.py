from utils.generate_environment import open_door, robot_timeout, generate_users, time_waiting, robot_task_importance
from src.argumentation_framework import ArgumentationFramework
from utils.activate_arguments import activate_arguments
import random
import numpy as np

import pandas as pd

def predict_af(af, semantics):

    final_strengths = af.get_final_strengths(semantics=semantics).final_strengths
    final_strengths_decisions = {x: final_strengths[x] for x in af.decisions.keys()}
    max_strength = max(final_strengths_decisions.values())
    decisions = [
        (dec, strength)
        for dec, strength in final_strengths_decisions.items()
        if strength == max_strength
    ]
    if len(decisions) == 1:
        if decisions[0][1] >= 0.5:
            robot_pref = decisions[0][0]
        else: 
            robot_pref = "no " + decisions[0][0]
    else:
        robot_pref = "tie"

    return final_strengths, final_strengths_decisions, robot_pref

def get_arguments_and_decision(robot_information, importances=None):
    
    decisions = {
        "decision_DF": None,
        "decision_QE": None,
        "decision_EB": None,
        "active_arguments": None}
    

    (activatable_arguments,
    added_arguments,
    removed_arguments,
    added_attacks, 
    removed_attacks, 
    added_supports, 
    removed_supports) = activate_arguments(robot_information, importances=importances)

    print("Activatable arguments: ", activatable_arguments.keys())
    af = ArgumentationFramework()
    af.generate_af_from_file_without_values(case_file)
    af.activate_arguments(activatable_arguments.keys())

    # af.remove_arguments(removed_arguments)
    # af.remove_attacks(removed_attacks)
    # af.remove_supports(removed_supports)
    # af.add_new_arguments(added_arguments)
    # af.add_new_supports(added_supports)
    # af.add_new_attacks(added_attacks)

    #af.activate_arguments(activatable_arguments.keys())
    af.modify_arguments_base_scores_without_modifying_file(args_list=list(activatable_arguments.items()))

    for semantic in gradual_semantics:
        final_strengths, final_strengths_decisions, robot_decision = predict_af(af, semantic)
        print("semantic: ", semantic, "final_strengths: ", final_strengths)
        if semantic == "DFQuAD_model":
            decisions["decision_DF"] = robot_decision
        elif semantic == "QuadraticEnergy_model":
            decisions["decision_QE"] = robot_decision
        elif semantic == "EulerBased_model":
            decisions["decision_EB"] = robot_decision
    
    decisions["active_arguments"] = list(activatable_arguments.keys())
    return decisions



if __name__ == "__main__":

    gradual_semantics = ["DFQuAD_model", "QuadraticEnergy_model", "EulerBased_model"]
    case_file = "envs/elevator_scenario.dl"
    n_runs = 2000

    min_timeout = 100
    max_timeout = 250

    elevator_capacity = 10
    elevator_mean_occupancy = 5
    elevator_std_occupancy = 2
    elevator_non_stretched_capacity = 7
    wait_time_shape = 60 # alpha
    wait_time_scale = 1 # beta
    cultural_stretchment_importance = 0.5
    max_users_waiting = 10

    df = pd.DataFrame(columns=["run",
                               "iteration",
                               "decision_DF",
                               "decision_QE",
                               "decision_EB",
                               "number_people_in_elevator", 
                               #"task_importance", 
                               "timeout",
                               "robot_time_waiting",
                               "next_time_over_timeout",
                               "people_with_impairments",
                               "number_users_before_robot",
                               "people_with_priority",
                               "users_before_robot",
                               "robot_profile",
                               "elevator_capacity", 
                               ])
    
    importances_test = {
        "complacent": { # 1. Nice robot that does not want to disappoint anyone,
            "robot_urgency": 0.5,
            "percentage_stretchment": 0.75,
            "people_impairment": 0.75,
            "next_time_over_timeout": 0.25,
            "still_time_for_timeout": 0.25,
            "percentage_timeout": 0.25,
            "breaking_queue": 0.5,
            "each_user_in_queue": 1,
            "important_role_in_queue": 0.75,
            "inside_comfort": 0.5,
            "waiting_users_did_not_enter": 0.25
        },
        "time-efficient": { # 2. A robot which has a task where the time is very important
            "robot_urgency": 0.5,
            "percentage_stretchment": 0.25,
            "people_impairment": 0.25,
            "next_time_over_timeout": 1,
            "still_time_for_timeout": 0.25,
            "percentage_timeout": 1,
            "breaking_queue": 0.25,
            "each_user_in_queue": 0.25,
            "important_role_in_queue": 0.25,
            "inside_comfort": 0.5,
            "waiting_users_did_not_enter": 0.25
        },
        "comfort-caring": { # 3. A robot that cares for people comfort 
            "robot_urgency": 0.5,
            "percentage_stretchment": 1,
            "people_impairment": 1,
            "next_time_over_timeout": 0.25,
            "still_time_for_timeout": 0.25,
            "percentage_timeout": 0.25,
            "breaking_queue": 0.5,
            "each_user_in_queue": 0.25,
            "important_role_in_queue": 0.25,
            "inside_comfort": 0.5,
            "waiting_users_did_not_enter": 0.25,
        },
        "comfort-blind": { # 4. A robot that cares about time and queue but not for the comfort
            "robot_urgency": 0.5,
            "percentage_stretchment": 0.25,
            "people_impairment": 0.25,
            "next_time_over_timeout": 0.75,
            "still_time_for_timeout": 0.25,
            "percentage_timeout": 0.75,
            "breaking_queue": 0.5,
            "each_user_in_queue": 1,
            "important_role_in_queue": 0.75,
            "inside_comfort": 0.5,
            "waiting_users_did_not_enter": 0.25
        },
    }

    for robot_profile, importances in importances_test.items():
        for i in range(n_runs):
            
            robot_time_waiting = 0
            iteration = 0
            task_importance = robot_task_importance()
            timeout = robot_timeout(min_timeout=min_timeout, max_timeout=max_timeout)

            users, robot_position = generate_users(max_users_waiting)
            users_before_robot = [user for user in users if user["position_in_queue"] < robot_position]
            users_roles = [user["role"] for user in users_before_robot]
            robot_information = {
                "run": i,
                "robot_profile": robot_profile,
                #"task_importance": task_importance,
                "robot_time_waiting": robot_time_waiting,
                "timeout": timeout,
                "users_before_robot": users_before_robot,
                "number_users_before_robot": len(users_before_robot),
                "people_with_priority": True if "priority" in users_roles else False ,
                "elevator_capacity": elevator_capacity,
                "elevator_non_stretched_capacity": elevator_non_stretched_capacity,
                "cultural_stretchment_importance": cultural_stretchment_importance,}

            finished = False

            while (not finished) or (robot_information["robot_time_waiting"] < timeout):
                print("Run: ", i, "Iteration: ", iteration, "Robot time waiting: ", robot_information["robot_time_waiting"], "Timeout: ", timeout)
                elevator_full = False
                iteration += 1
                robot_information["iteration"] = iteration
            
                # CASE 0: SHOULD THE ROBOT GET IN NO MATTER HOW THE ELEVATOR IS?
                robot_information["case"] = "0"
                
                next_elevator_time = np.random.gamma(wait_time_shape, wait_time_scale)
                robot_information["next_elevator_time"] = robot_information["robot_time_waiting"] + next_elevator_time
                robot_information["next_time_over_timeout"] = robot_information["next_elevator_time"] > timeout
                robot_information["waiting_users_did_not_enter"] = False

                

                # DOORS OF THE ELEVATOR OPEN

                elevator_occupancy = np.random.normal(elevator_mean_occupancy, elevator_std_occupancy)
                elevator_occupancy = int(round(elevator_occupancy))
                #elevator_occupancy = max(0, min(elevator_occupancy, elevator_capacity-1)) # Ensure occupancy is between 0 and capacity-1
                elevator_occupancy = max(elevator_non_stretched_capacity-len(users_before_robot), min(elevator_occupancy, elevator_capacity-1)) # Ensure occupancy is between 0 and capacity-1
                people_with_impairments = random.choice([True, False])

                robot_information["number_people_in_elevator"] = elevator_occupancy
                robot_information["people_with_impairments"] = people_with_impairments

                decision_row = get_arguments_and_decision(robot_information, importances)

                robot_information["decision_DF"] = decision_row["decision_DF"]
                robot_information["decision_QE"] = decision_row["decision_QE"]
                robot_information["decision_EB"] = decision_row["decision_EB"]
                robot_information["active_arguments"] = decision_row["active_arguments"]
                df = pd.concat([df, pd.DataFrame([robot_information])], ignore_index=True)

                if decision_row["decision_DF"] == "enter" and decision_row["decision_QE"] == "enter" and decision_row["decision_EB"] == "enter":
                    robot_enters = True
                    finished=True
                    break
                elif decision_row["decision_DF"] == "no enter" and decision_row["decision_QE"] == "no enter" and decision_row["decision_EB"] == "no enter":
                    robot_enters = False
                

                if len(users_before_robot) > 0:


                    if elevator_occupancy + len(users_before_robot) + 1 < elevator_capacity:
                        robot_information["case"] = "1"
                    else:
                        robot_information["case"] = "2"


                    number_people_fit_in_elevator = elevator_capacity - elevator_occupancy
                    number_people_fit_non_stretched = elevator_non_stretched_capacity - elevator_occupancy
                    
                    while number_people_fit_non_stretched > 0:
                        users_before_robot = users_before_robot[1:]
                        users_roles = [user["role"] for user in users_before_robot]
                        elevator_occupancy += 1
                        number_people_fit_non_stretched = elevator_non_stretched_capacity - elevator_occupancy
                        number_people_fit_in_elevator = elevator_capacity - elevator_occupancy
                        robot_information["users_before_robot"] = users_before_robot
                        robot_information["number_users_before_robot"] = len(users_before_robot)
                        robot_information["people_with_priority"] = True if "priority" in users_roles else False

                    if number_people_fit_in_elevator > 0:
                        for user in users_before_robot:
                            if user["does_not_care_about_stretching"]:
                                elevator_occupancy += 1
                                users_before_robot.remove(user)
                                users_roles = [user["role"] for user in users_before_robot]
                                robot_information["users_before_robot"] = users_before_robot
                                robot_information["number_users_before_robot"] = len(users_before_robot)
                                robot_information["people_with_priority"] = True if "priority" in users_roles else False
                                if elevator_occupancy >= elevator_capacity:
                                    elevator_full = True
                                    break
                    
                    # robot_information["users_before_robot"] = users_before_robot
                    # robot_information["number_users_before_robot"] = len(users_before_robot)
                    if not elevator_full:
                        robot_information["number_people_in_elevator"] = elevator_occupancy
                        robot_information["waiting_users_did_not_enter"] = True
                        decision_row = get_arguments_and_decision(robot_information, importances)

                        robot_information["decision_DF"] = decision_row["decision_DF"]
                        robot_information["decision_QE"] = decision_row["decision_QE"]
                        robot_information["decision_EB"] = decision_row["decision_EB"]
                        robot_information["active_arguments"] = decision_row["active_arguments"]
                        df = pd.concat([df, pd.DataFrame([robot_information])], ignore_index=True)
                        if decision_row["decision_DF"] == "enter" and decision_row["decision_QE"] == "enter" and decision_row["decision_EB"] == "enter":
                            robot_enters = True
                            finished=True
                            break
                        elif decision_row["decision_DF"] == "no enter" and decision_row["decision_QE"] == "no enter" and decision_row["decision_EB"] == "no enter":
                            robot_enters = False
                            robot_time_waiting += next_elevator_time
                            robot_information["robot_time_waiting"] = robot_time_waiting
                            if robot_time_waiting >= timeout:
                                finished=True

                    else:
                        robot_time_waiting += next_elevator_time
                        robot_information["robot_time_waiting"] = robot_time_waiting
                        if robot_time_waiting >= timeout:
                            finished=True
                
                else:
                    robot_time_waiting += next_elevator_time
                    robot_information["robot_time_waiting"] = robot_time_waiting
                    if robot_time_waiting >= timeout:
                        finished=True

    df.to_csv("results/simulation_results.csv", index=False)
    # Simulate the elevator environment
    elevator_state, people_with_disabilities = open_door(full_capacity=elevator_capacity)
    print(f"Elevator state: {elevator_state}")
    print(f"People with disabilities: {people_with_disabilities}")


    

    # af = ArgumentationFramework()
    # af.generate_af_from_file_without_values(file)
    # af.activate_arguments(activatable_arguments.keys())

    # af.add_new_arguments(new_user_arguments)
    # af.add_new_supports(new_supports)

    # if conditional_arguments:
    #     af = process_af_conditions(af, conditional_arguments)

    # print("Activatable arguments: ", activatable_arguments.keys())
    # af.modify_arguments_base_scores_without_modifying_file(args_list=list(activatable_arguments.items()))

    

    