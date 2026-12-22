def run_dynamic(user_input):
    # ruleid: disallow-eval
    return eval(user_input)

def run_safe(data):
    # ok: disallow-eval
    return int(data)