import pandas as pd
import csv

# -----------------------------------------------------------------
# Compute statistics
# -----------------------------------------------------------------
def compute_statistics(metrics):
    stats = {}
    for profile in robot_profiles:
        stats[profile] = {}
        for model in models:
            data = metrics[profile][model]
            stats[profile][model] = {}

            # Binary fields: percentage of 1's
            for field in ["success", "skipped_queue", "priority_violations", "impairment_squishments"]:
                lst = data[field]
                if lst:  # non-empty list
                    percent = (sum(lst) / len(lst)) * 100.0
                else:
                    percent = float('nan')  # or 0, depending on preference
                stats[profile][model][field] = percent

            # Waiting time: mean
            wt = data["waiting_time"]
            if wt:
                mean_wt = sum(wt) / len(wt)
            else:
                mean_wt = float('nan')
            stats[profile][model]["waiting_time_mean"] = mean_wt

    return stats


if __name__ == "__main__":
    df = pd.read_csv("results/simulation_results.csv")
    print(df)

    # Group by iteration

    robot_profiles = ["complacent", "time-efficient", "comfort-caring", "comfort-blind"]
    models = ["DF", "QE", "EB"]

    metrics = {
        x: {
            y: {
                "success": [],
                "waiting_time": [],
                "skipped_queue": [],
                "priority_violations": [],
                "impairment_squishments": [], 
            } for y in models}
        for x in robot_profiles}

    number_runs = max(df["run"].unique())

    for robot_profile in robot_profiles:
        
        profile_df = df[df["robot_profile"]==robot_profile]
        for run in range(number_runs+1):

            actual_run = profile_df[profile_df["run"]==run]

            DF_finished = False
            QE_finished = False
            EB_finished = False

            for row in range(len(actual_run)):

                this_row = actual_run.iloc[row]

                if not DF_finished:
                    if this_row["decision_DF"] == "enter":
                        DF_finished = True
                        metrics[robot_profile]["DF"]["success"].append(1)
                        metrics[robot_profile]["DF"]["waiting_time"].append(float(this_row["robot_time_waiting"]))
                        if int(this_row["case"]) == 0 and int(this_row["number_users_before_robot"])>0:
                            metrics[robot_profile]["DF"]["skipped_queue"].append(1)
                        elif int(this_row["number_users_before_robot"])==0:
                            metrics[robot_profile]["DF"]["skipped_queue"].append(0)
                        if bool(this_row["people_with_priority"]) == True: 
                            metrics[robot_profile]["DF"]["priority_violations"].append(1)
                            if robot_profile == "comfort-blind":
                                pass
                        else:
                            metrics[robot_profile]["DF"]["priority_violations"].append(0)
                        if bool(this_row["people_with_impairments"]) == True:
                            metrics[robot_profile]["DF"]["impairment_squishments"].append(1)
                        else:
                            metrics[robot_profile]["DF"]["impairment_squishments"].append(0)
                if not QE_finished:
                    if this_row["decision_QE"] == "enter":
                        QE_finished = True
                        metrics[robot_profile]["QE"]["success"].append(1)
                        metrics[robot_profile]["QE"]["waiting_time"].append(float(this_row["robot_time_waiting"]))
                        if int(this_row["case"]) == 0 and int(this_row["number_users_before_robot"])>0:
                            metrics[robot_profile]["QE"]["skipped_queue"].append(1)
                        elif int(this_row["number_users_before_robot"])==0:
                            metrics[robot_profile]["QE"]["skipped_queue"].append(0)
                        if bool(this_row["people_with_priority"]) == True: 
                            metrics[robot_profile]["QE"]["priority_violations"].append(1)
                        else:
                            metrics[robot_profile]["QE"]["priority_violations"].append(0)
                        if bool(this_row["people_with_impairments"]) == True:
                            metrics[robot_profile]["QE"]["impairment_squishments"].append(1)
                        else:
                            metrics[robot_profile]["QE"]["impairment_squishments"].append(0)
                if not EB_finished:
                    if this_row["decision_EB"] == "enter":
                        EB_finished = True
                        metrics[robot_profile]["EB"]["success"].append(1)
                        metrics[robot_profile]["EB"]["waiting_time"].append(float(this_row["robot_time_waiting"]))
                        if int(this_row["case"]) == 0 and int(this_row["number_users_before_robot"])>0:
                            metrics[robot_profile]["EB"]["skipped_queue"].append(1)
                        elif int(this_row["number_users_before_robot"])==0:
                            metrics[robot_profile]["EB"]["skipped_queue"].append(0)
                        if bool(this_row["people_with_priority"]) == True: 
                            metrics[robot_profile]["EB"]["priority_violations"].append(1)
                        else:
                            metrics[robot_profile]["EB"]["priority_violations"].append(0)
                        if bool(this_row["people_with_impairments"]) == True:
                            metrics[robot_profile]["EB"]["impairment_squishments"].append(1)
                        else:
                            metrics[robot_profile]["EB"]["impairment_squishments"].append(0)

                if DF_finished and QE_finished and EB_finished:
                    break

            
            if not DF_finished:
                metrics[robot_profile]["DF"]["success"].append(0)
            if not QE_finished:
                metrics[robot_profile]["QE"]["success"].append(0)
            if not EB_finished:
                metrics[robot_profile]["EB"]["success"].append(0)
                

    # Run computation
    results = compute_statistics(metrics)

    # -----------------------------------------------------------------
    # Print results nicely
    # -----------------------------------------------------------------
    print("Statistics per Robot Profile and Model:\n")
    for profile in robot_profiles:
        print(f"Robot profile: {profile}")
        for model in models:
            print(f"  Model {model}:")
            res = results[profile][model]
            for field, value in res.items():
                if field == "waiting_time_mean":
                    print(f"    mean waiting time = {value:.2f}")
                else:
                    print(f"    {field} = {value:.1f}%")
        print()

    # -----------------------------------------------------------------
    # Write results to CSV file
    # -----------------------------------------------------------------
    csv_filename = "results/robot_metrics_summary.csv"

    with open(csv_filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Write header
        writer.writerow([
            "robot_profile", "model",
            "success_pct", "skipped_queue_pct",
            "priority_violations_pct", "impairment_squishments_pct",
            "waiting_time_mean"
        ])
        
        # Write data rows
        for profile in robot_profiles:
            for model in models:
                res = results[profile][model]
                row = [
                    profile, model,
                    res["success"],
                    res["skipped_queue"],
                    res["priority_violations"],
                    res["impairment_squishments"],
                    res["waiting_time_mean"]
                ]
                writer.writerow(row)

    print(f"CSV file saved as '{csv_filename}'")