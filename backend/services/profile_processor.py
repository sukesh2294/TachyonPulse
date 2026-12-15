def aggregate_profile(profile_data):
    combined={}
    for item in profile_data:
        name =item["function"]
        samples=item["samples"]
        if not name or samples < 0:
            continue
        if name in combined:
            combined[name] +=samples
        else:
            combined[name] =samples
    return combined

def process_profile(profile_data):
    combined=aggregate_profile(profile_data)
    total_samples=sum(combined.values())
    result =[]
    for name, samples in combined.items():
        percentage=0
        if total_samples >0:
            percentage =(samples / total_samples) *100
        result.append({
            "function": name,
            "samples": samples,
            "percentage": round(percentage, 2)})
    
    result.sort(key=lambda item: item["samples"], reverse=True)
    return result