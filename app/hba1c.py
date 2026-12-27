def calc_hba1c(avg_mgdl):
    if avg_mgdl is None or avg_mgdl <= 0: return None
    return (avg_mgdl + 46.7) / 28.7

def hba1c_tag(hba1c):
    if hba1c is None: return "none"
    if hba1c < 7.0: return "good"
    if hba1c < 8.0: return "ok"
    return "bad"
