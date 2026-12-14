def process_profile(profile_data):
    total_samples = sum(item["samples"] for item in profile_data)

    result = []
    for item in profile_data:
        percentage=0

        if total_samples>0:
            percentage = (item["samples"]/total_samples)*100
        result.append({
            "function": item["function"],
            "samples": item["samples"],
            "percentage": round(percentage, 2)
        })
    return result