import numpy as np
from typing import List, Tuple
import re
from src.argument import Argument

from qbaf import QBAFramework, QBAFARelations
from qbaf_visualizer.Visualizer import visualize
import matplotlib.pyplot as plt
import copy


class ArgumentationFramework:

    # TODO: Create method to add argument and its relations in the .dl file
    # TODO: Create

    def __init__(
        self, values_path="", scoring="linear", small_gap=1, large_gap=3
    ) -> None:
        self.arguments = {}
        self.attacks = []
        self.supports = []
        self.decisions = {}
        self.arguments_without_decisions = []
        self.values_path = values_path
        self.value_base_scoring = scoring
        self.small_gap = small_gap
        self.large_gap = large_gap
        self.order = None
        self.values_dict = {}
        self.layers = {}

        self.active_arguments = {}
        self.active_attacks = []
        self.active_supports = []
        self.qbaf = None

    def compute_base_score_from_rank(self, rank, total_ranks, a=0, b=0, tmax=1, tmin=0):
        """
        Compute the value based on the rank.
        The value is computed as 1/(rank+1) to ensure that higher ranks have lower values.
        """
        method = self.value_base_scoring
        if method == "from_rank":
            return (total_ranks - rank + 1) / (total_ranks + 1)
        elif method == "from_rank_edged":
            return tmin + (tmax - tmin) * (total_ranks - rank) / (total_ranks - 1)
        elif method == "from_rank_edged_a_b":
            return (total_ranks - rank + a) / (total_ranks - 1 + b)
        elif method == "linear":
            return 1 + (1 - rank) / total_ranks
        elif method == "inverse":
            return 1 / rank
        elif method == "inverse_quadratic":
            return 1 / (rank) ** 2
        elif method == "inverse_cubic":
            return 1 / (rank) ** 3
        elif method == "tanh":
            return (-np.tanh(rank - 2) + 1) / 2
        elif method == "sigmoid":
            return 1 / (1 + np.exp(rank - 2))
        else:
            raise ValueError(
                "Invalid scoring method. Choose 'from_rank', 'linear', 'inverse', 'inverse_quadratic', 'inverse_cubic', 'tanh' or 'sigmoid'."
            )

    def parse_expression(self, line: str) -> List[str]:
        """
        Parse the expression from the line and return a list of tokens.
        The expression is expected to be in the format: "a > b = c >> d"
        where '>' indicates a stronger relation, '=' indicates equality, and '>>' indicates a much stronger relation.
        """
        # Remove whitespace
        expr = line.replace(" ", "")

        # Check if the line is empty
        if not expr:
            return []
        # Check if the line contains only whitespace
        if not expr.strip():
            return []

        # Remove comments
        expr = re.sub(r"#.*", "", expr)

        # Remove any leading or trailing whitespace
        line = expr.strip()

        # Check if the line is a valid expression
        if not re.match(
            r"^[a-zA-Z0-9_]+(\s*>>\s*[a-zA-Z0-9_]+|\s*>\s*[a-zA-Z0-9_]+|\s*=\s*[a-zA-Z0-9_]+)*$",
            line,
        ):
            raise ValueError(f"Invalid expression: {line}")
        # Split into tokens (letters and operators)
        self.order = line
        tokens = re.split(r"(>>|>|=)", line)
        return tokens

    def get_values_base_scores(self):
        """
        Read the values from the file and compute the base scores for each value.
        The file is expected to contain a single line with the format:
        "a > b = c >> d"
        where '>' indicates a stronger relation, '=' indicates equality, and '>>' indicates a much stronger relation.
        """

        values = {}
        try:
            with open(self.values_path, "r") as file:
                line = file.readline().strip()
                tokens = self.parse_expression(line)
            if not tokens:
                # print(
                #     f"No valid tokens found in {self.values_path}. Setting all values to 0.5."
                # )
                return {}

            # ranking = {}
            # current_level = 1
            # # Split by '>' first to get groups
            # groups = [group.strip() for group in line.split(">")]
            # for group in groups:
            #     items = [item.strip() for item in group.split("=")]
            #     ranking[current_level] = items
            #     current_level += 1

            current_rank_value = 1
            prev_value = tokens[0]
            values[prev_value] = current_rank_value

            i = 1
            while i < len(tokens):
                operator = tokens[i]
                current_value = tokens[i + 1]

                if operator == "=":
                    values[current_value] = values[prev_value]
                elif operator == ">":
                    current_rank_value = values[prev_value] + self.small_gap
                    values[current_value] = current_rank_value
                elif operator == ">>":
                    current_rank_value = values[prev_value] + self.large_gap
                    values[current_value] = current_rank_value

                prev_value = current_value
                i += 2

            max_rank = current_rank_value

            for value, rank in values.items():
                if max_rank == 1:
                    base_score = 0.5
                else:
                    base_score = self.compute_base_score_from_rank(rank, max_rank)
                values[value] = base_score
            return values

        except FileNotFoundError:
            # print(f"File {self.values_path} not found. Setting all values to 0.5.")
            return {}

    def get_values_base_scores_from_order(self, order, a=0, b=0, tmax=1, tmin=0):
        """
        Read the values from the file and compute the base scores for each value.
        The file is expected to contain a single line with the format:
        "a > b = c >> d"
        where '>' indicates a stronger relation, '=' indicates equality, and '>>' indicates a much stronger relation.
        """

        values = {}
        try:
            tokens = self.parse_expression(order)
            if not tokens:
                print("")
                return {}

            # ranking = {}
            # current_level = 1
            # # Split by '>' first to get groups
            # groups = [group.strip() for group in line.split(">")]
            # for group in groups:
            #     items = [item.strip() for item in group.split("=")]
            #     ranking[current_level] = items
            #     current_level += 1

            current_rank_value = 1
            prev_value = tokens[0]
            values[prev_value] = current_rank_value

            i = 1
            while i < len(tokens):
                operator = tokens[i]
                current_value = tokens[i + 1]

                if operator == "=":
                    values[current_value] = values[prev_value]
                elif operator == ">":
                    current_rank_value = values[prev_value] + self.small_gap
                    values[current_value] = current_rank_value
                elif operator == ">>":
                    current_rank_value = values[prev_value] + self.large_gap
                    values[current_value] = current_rank_value

                prev_value = current_value
                i += 2

            total_ranks = current_rank_value

            for value, rank in values.items():
                if total_ranks == 1:
                    base_score = 0.5
                else:
                    base_score = self.compute_base_score_from_rank(
                        rank, total_ranks, a=a, b=b, tmax=tmax, tmin=tmin
                    )
                    if base_score > tmax:
                        base_score = tmax
                    if base_score < tmin:
                        base_score = tmin
                values[value] = base_score
            print("Order: ", order)
            print("Value base scores", values)
            return values

        except FileNotFoundError:
            # print(f"File {self.values_path} not found. Setting all values to 0.5.")
            return {}

    def generate_af_from_file_without_values(self, file_path):
        # Define structures to hold parsed data

        default_base_score = 0.5

        # print("Values dict: ", self.values_dict)

        # Read and parse the .dl file
        with open(file_path, "r") as file:
            for line in file:
                # Strip whitespace and skip empty lines
                line = line.strip()
                if not line:
                    continue

                # Match and parse arguments with or without weight
                arg_match = re.match(r"arg\((\w+)(?:,\s*([0-9.]+))?\)", line)
                if arg_match:
                    arg_name = arg_match.group(1)
                    value = str(arg_match.group(2)) if arg_match.group(2) else ""
                    if (
                        value == ""
                        or value not in self.values_dict.keys()
                        or not self.values_dict
                    ):
                        # If the value is empty or not in the dictionary, use the default base score
                        # If no value is provided, use the default base score
                        base_score = default_base_score
                    else:
                        # If a value is provided, use the corresponding value from the dictionary
                        base_score = self.values_dict[value]
                    self.arguments[arg_name] = Argument(
                        id=arg_name, value=value, base_score=base_score
                    )
                    continue

                # Match and parse arguments with or without weight
                dec_match = re.match(r"dec\((\w+)(?:,\s*([0-9.]+))?\)", line)
                if dec_match:
                    arg_name = dec_match.group(1)
                    base_score = (
                        float(dec_match.group(2))
                        if dec_match.group(2)
                        else default_base_score
                    )
                    self.arguments[arg_name] = Argument(
                        id=arg_name, base_score=base_score
                    )
                    self.decisions[arg_name] = self.arguments[arg_name]
                    continue

                # Match and parse attack relations
                att_match = re.match(r"att\((\w+),\s*(\w+)\)", line)
                if att_match:
                    attacker = att_match.group(1)
                    target = att_match.group(2)
                    self.attacks.append((attacker, target))

                    self.arguments[attacker].add_node_attacking(target)
                    self.arguments[target].add_node_attacker(attacker)

                    continue

                # Match and parse support relations
                supp_match = re.match(r"sup\((\w+),\s*(\w+)\)", line)
                if supp_match:
                    supporter = supp_match.group(1)
                    target = supp_match.group(2)
                    self.supports.append((supporter, target))

                    self.arguments[supporter].add_node_supporting(target)
                    self.arguments[target].add_node_supporter(supporter)
                    continue

                self.active_arguments = self.decisions

        self.active_attacks = self.attacks
        self.active_supports = self.supports
        self.active_arguments = self.arguments
        self.arguments_without_decisions = {
            arg: self.arguments[arg]
            for arg in self.arguments.keys()
            if arg not in self.decisions
        }
        self.compute_layers()


    def generate_af_from_file(self, file_path):
        # Define structures to hold parsed data

        default_base_score = 0.5

        self.values_dict = self.get_values_base_scores()
        # print("Values dict: ", self.values_dict)

        # Read and parse the .dl file
        with open(file_path, "r") as file:
            for line in file:
                # Strip whitespace and skip empty lines
                line = line.strip()
                if not line:
                    continue

                # Match and parse arguments with or without weight
                # arg_match = re.match(r"arg\((\w+)(?:,\s*([0-9.]+))?\)", line) THIS ONE WAS USED BBEFORE, SINCE WE SET THE BASE SCORE VALUES IN THE .DL FILE
                arg_match = re.match(r"arg\((\w+),\s*(\w+)\)", line)
                if arg_match:
                    arg_name = arg_match.group(1)
                    value = str(arg_match.group(2)) if arg_match.group(2) else ""
                    if (
                        value == ""
                        or value not in self.values_dict.keys()
                        or not self.values_dict
                    ):
                        # If the value is empty or not in the dictionary, use the default base score
                        # If no value is provided, use the default base score
                        base_score = default_base_score
                    else:
                        # If a value is provided, use the corresponding value from the dictionary
                        base_score = self.values_dict[value]
                    self.arguments[arg_name] = Argument(
                        id=arg_name, value=value, base_score=base_score
                    )
                    continue

                # Match and parse arguments with or without weight
                dec_match = re.match(r"dec\((\w+)(?:,\s*([0-9.]+))?\)", line)
                if dec_match:
                    arg_name = dec_match.group(1)
                    base_score = (
                        float(dec_match.group(2))
                        if dec_match.group(2)
                        else default_base_score
                    )
                    self.arguments[arg_name] = Argument(
                        id=arg_name, base_score=base_score
                    )
                    self.decisions[arg_name] = self.arguments[arg_name]
                    continue

                # Match and parse attack relations
                att_match = re.match(r"att\((\w+),\s*(\w+)\)", line)
                if att_match:
                    attacker = att_match.group(1)
                    target = att_match.group(2)
                    self.attacks.append((attacker, target))

                    self.arguments[attacker].add_node_attacking(target)
                    self.arguments[target].add_node_attacker(attacker)

                    continue

                # Match and parse support relations
                supp_match = re.match(r"sup\((\w+),\s*(\w+)\)", line)
                if supp_match:
                    supporter = supp_match.group(1)
                    target = supp_match.group(2)
                    self.supports.append((supporter, target))

                    self.arguments[supporter].add_node_supporting(target)
                    self.arguments[target].add_node_supporter(supporter)
                    continue

                self.active_arguments = self.decisions

        self.active_attacks = self.attacks
        self.active_supports = self.supports
        self.active_arguments = self.arguments
        self.arguments_without_decisions = {
            arg: self.arguments[arg]
            for arg in self.arguments.keys()
            if arg not in self.decisions
        }
        self.compute_layers()

    def add_new_arguments(self, list_arguments):
        if list_arguments:

            for arg, base_score in list_arguments:
                self.arguments[arg] = Argument(
                        id=arg, value="", base_score=base_score
                    )
                self.active_arguments[arg] = self.arguments[arg]
        #self.active_arguments = self.arguments

    def add_new_supports(self, list_supports):
        if list_supports:

            for arg_from, arg_to in list_supports:
                self.supports.append((arg_from, arg_to))
                self.active_supports.append((arg_from, arg_to))
                self.arguments[arg_from].add_node_supporting(arg_to)
                self.arguments[arg_to].add_node_supporter(arg_from)
                self.active_arguments[arg_from].add_node_supporting(arg_to)
                self.active_arguments[arg_to].add_node_supporter(arg_from)
        #self.active_supports = self.supports

    def add_new_attacks(self, list_attacks):
        if list_attacks:
            for arg_from, arg_to in list_attacks:
                self.attacks.append((arg_from, arg_to))
                self.active_attacks.append((arg_from, arg_to))
                self.arguments[arg_from].add_node_attacking(arg_to)
                self.arguments[arg_to].add_node_attacker(arg_from)
                self.active_arguments[arg_from].add_node_attacking(arg_to)
                self.active_arguments[arg_to].add_node_attacker(arg_from)
        #self.active_attacks = self.attacks

    def remove_arguments(self, list_arguments):
        if list_arguments:
            for arg in list_arguments:
                if arg in self.arguments:
                    del self.arguments[arg]
                    del self.active_arguments[arg]
                    
                    # Remove all attacks and supports related to the removed argument
                    self.attacks = [
                        att
                        for att in self.attacks
                        if att[0] != arg and att[1] != arg
                    ]
                    self.supports = [
                        sup
                        for sup in self.supports
                        if sup[0] != arg and sup[1] != arg
                    ]
                    self.active_attacks = [
                        att
                        for att in self.active_attacks
                        if att[0] != arg and att[1] != arg
                    ]
                    self.active_supports = [
                        sup
                        for sup in self.active_supports
                        if sup[0] != arg and sup[1] != arg
                    ]
        #self.active_attacks = self.attacks
        #self.active_supports = self.supports
    def remove_supports(self, list_supports):
        if list_supports:
            for arg_from, arg_to in list_supports:
                if (arg_from, arg_to) in self.supports:
                    self.supports.remove((arg_from, arg_to))
                    self.active_supports.remove((arg_from, arg_to))
                    self.arguments[arg_from].remove_node_supporting(arg_to)
                    self.arguments[arg_to].remove_node_supporter(arg_from)
                    # self.active_arguments[arg_from].remove_node_supporting(arg_to)
                    # self.active_arguments[arg_to].remove_node_supporter(arg_from)
        #self.active_supports = self.supports

    def remove_attacks(self, list_attacks):
        if list_attacks:
            for arg_from, arg_to in list_attacks:
                if (arg_from, arg_to) in self.attacks:
                    self.attacks.remove((arg_from, arg_to))
                    self.active_attacks.remove((arg_from, arg_to))
                    self.arguments[arg_from].remove_node_attacking(arg_to)
                    self.arguments[arg_to].remove_node_attacker(arg_from)
                    # self.active_arguments[arg_from].remove_node_attacking(arg_to)
                    # self.active_arguments[arg_to].remove_node_attacker(arg_from)
        #self.active_attacks = self.attacks

    def compute_layers(self):
        """
        Compute the layers of the argumentation framework.
        Layers are computed based on the attack relations.
        """
        layers = {}

        actual_layer = 0
        layers[actual_layer] = list(self.decisions.keys())

        while True:
            next_layer = []

            current_layer_attacking_args = [
                att[0] for att in self.attacks if att[1] in layers[actual_layer]
            ]

            next_layer.extend(current_layer_attacking_args)

            current_layer_supporting_args = [
                sup[0] for sup in self.supports if sup[1] in layers[actual_layer]
            ]

            next_layer.extend(current_layer_supporting_args)

            if not next_layer:
                break

            actual_layer += 1
            layers[actual_layer] = next_layer

        self.layers = layers
        # print("Layers: ", self.layers)

    def activate_all_arguments(self):
        self.active_attacks = self.attacks
        self.active_supports = self.supports
        self.active_arguments = self.arguments

    def activate_additional_arguments(self, args):

        for arg in args:
            if arg not in self.active_arguments.keys():
                self.active_arguments[arg] = self.arguments[arg]
                self.active_attacks += [
                    att
                    for att in self.attacks
                    if att[0] == arg and att[1] in self.active_arguments.keys()
                ]
                self.active_attacks += [
                    att
                    for att in self.attacks
                    if att[1] == arg and att[0] in self.active_arguments.keys()
                ]
                self.active_supports += [
                    sup
                    for sup in self.supports
                    if sup[0] == arg and sup[1] in self.active_arguments.keys()
                ]
                self.active_supports += [
                    sup
                    for sup in self.supports
                    if sup[1] == arg and sup[0] in self.active_arguments.keys()
                ]
                self.active_attacks = list(set(self.active_attacks))
                self.active_supports = list(set(self.active_supports))

    def activate_arguments(self, args):

        self.active_arguments = {
            arg: arg_obj for arg, arg_obj in self.arguments.items() if arg in args
        }

        self.active_attacks = [
            att for att in self.attacks if att[0] in args and att[1] in args
        ]
        self.active_supports = [
            sup for sup in self.supports if sup[0] in args and sup[1] in args
        ]

        self.activate_additional_arguments(self.decisions.keys())

        # print("New active_attacks: ", self.active_attacks)
        # print("New active supports: ", self.active_supports)

    def set_arguments_values_scores(self, values_scores: List[Tuple[str, float]]):

        for value, score in values_scores:
            for arg in self.arguments.values():
                if arg.value == value:
                    arg.base_score = score

    def modify_arguments_base_scores_without_modifying_file(self, args_list):
        for arg, base_score in args_list:
            if arg in self.arguments:
                self.arguments[arg].base_score = base_score
            else:
                print("Argument. ", arg, " -> not in arguments")

    def set_all_argument_base_scores_to_value(self, value):

        for arg in self.arguments:
            self.arguments[arg].base_score = value

    def get_final_strengths(self, semantics="QuadraticEnergy_model"):
        """
        Solves qbaf to get final strength of arguments
        semantics: # Nico potyka suggests this semantics in 2019, better than exponent-based semantics https://hal.science/hal-04530784/document
        """
        args = []
        base_scores = []
        for id, arg_object in self.active_arguments.items():
            args.append(id)
            base_scores.append(arg_object.base_score)

        self.qbaf = QBAFramework(
            args,
            base_scores,
            self.active_attacks,
            self.active_supports,
            semantics=semantics,
        )

        return self.qbaf

    def compute_value_influence(
        self, target_arg, value, original_score, semantic, epsilon=1e-5
    ):
        # Perturb the base score by a small amount
        pos_change = original_score + epsilon
        if pos_change > 1.0:
            pos_change = 1
        self.set_arguments_values_scores([(value, pos_change)])
        strength_plus = self.get_final_strengths(semantics=semantic).final_strengths[
            target_arg
        ]
        pos_change = original_score - epsilon
        if pos_change < 0.0:
            pos_change = 0
        self.set_arguments_values_scores([(value, pos_change)])
        strength_minus = self.get_final_strengths(semantics=semantic).final_strengths[
            target_arg
        ]
        # Restore the original base score
        self.set_arguments_values_scores([(value, original_score)])
        # Compute the influence as the change in strength divided by 2 * epsilon
        influence = (strength_plus - strength_minus) / (2 * epsilon)
        return influence

    def compute_argument_gradient(self, arg1, arg2, semantic, h=1e-5, values=False):

        initial_strengths = self.get_final_strengths(semantics=semantic).final_strengths
        original_strength = initial_strengths[arg2]
        # grad.algorithms.computeStrengthValues(af, agg_f, inf_f)
        # original_strength = arg2.get_strength()
        initial_base_score = self.active_arguments[arg1].base_score

        # af.set_arguments_values_scores([(arg1, initial_weight+h)])
        pos_change = initial_base_score + h
        if pos_change > 1.0:
            pos_change = 1
        self.modify_arguments_base_scores_without_modifying_file([(arg1, pos_change)])
        strengths = self.get_final_strengths(semantics=semantic).final_strengths
        counterfactual_strength = strengths[arg2]
        gradient = (counterfactual_strength - original_strength) / h
        self.modify_arguments_base_scores_without_modifying_file(
            [(arg1, initial_base_score)]
        )
        return gradient
    
    def compute_argument_gradient_only_difference(self, arg1, arg2, semantic, h=1e-5,):

        initial_strengths = self.get_final_strengths(semantics=semantic).final_strengths
        original_strength = initial_strengths[arg2]
        # grad.algorithms.computeStrengthValues(af, agg_f, inf_f)
        # original_strength = arg2.get_strength()
        initial_base_score = self.active_arguments[arg1].base_score

        # af.set_arguments_values_scores([(arg1, initial_weight+h)])
        pos_change = initial_base_score - h
        if pos_change < 0:
            pos_change = 0
        self.modify_arguments_base_scores_without_modifying_file([(arg1, pos_change)])
        strengths = self.get_final_strengths(semantics=semantic).final_strengths
        counterfactual_strength = strengths[arg2]
        gradient = (original_strength - counterfactual_strength) / h
        self.modify_arguments_base_scores_without_modifying_file(
            [(arg1, initial_base_score)]
        )
        return gradient
    

    def compute_removal_argument_attribution_explanation(self, arg1, arg2, semantic):

        initial_strengths = self.get_final_strengths(semantics=semantic).final_strengths
        original_strength = initial_strengths[arg2]
        old_argument = copy.deepcopy(self.arguments[arg1])
        self.remove_arguments([arg1])
        strengths = self.get_final_strengths(semantics=semantic).final_strengths
        counterfactual_strength = strengths[arg2]
        attribution = original_strength - counterfactual_strength

        self.add_new_arguments([(old_argument.id, old_argument.base_score)])
        for attacker in old_argument.attackers:
            self.add_new_attacks([(attacker, old_argument.id)])
        for supporter in old_argument.supporters:
            self.add_new_supports([(supporter, old_argument.id)])
        for attacked in old_argument.attacking:
            self.add_new_attacks([(old_argument.id, attacked)])
        for supported in old_argument.supporting:
            self.add_new_supports([(old_argument.id, supported)])

        return attribution
