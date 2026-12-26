"""A one-switch ferry puzzle. Run with python3 tide.py and enter one action per line."""
ROOMS = {"pier": {"east": "winch"}, "winch": {"west": "pier", "board": "ferry"},
         "ferry": {"leave": "winch", "sail": "island"}, "island": {}}


def step(room, raised, action):
    if action == "pull" and room == "winch":
        return room, True
    if action == "board" and not raised:
        if room == "winch":
            print("Try pull first.")
        return room, raised
    return ROOMS[room].get(action, room), False


if __name__ == "__main__":
    room, raised = "pier", False
    while room != "island":
        print(room, "raised" if raised else "lowered")
        room, raised = step(room, raised, input("> "))
    print("island")
