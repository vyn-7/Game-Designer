"""A one-switch ferry puzzle. Run with python3 tide.py and enter one action per line."""
ROOMS = {"pier": {"east": "winch"}, "winch": {"west": "pier", "board": "ferry"},
         "ferry": {"leave": "winch", "sail": "island"}, "island": {}}


def step(room, raised, action):
    if action == "pull" and room == "winch":
        return room, True
    if action == "board" and not raised:
        return room, raised
    return ROOMS[room].get(action, room), False


if __name__ == "__main__":
    room, raised = "pier", False
    saved = None
    while room != "island":
        print(room, "raised" if raised else "lowered")
        action = input("> ")
        if action == "undo":
            if saved is None:
                print("empty")
            else:
                room, raised = saved
                saved = None
                print("rewound")
            continue
        new_room, new_raised = step(room, raised, action)
        if (new_room, new_raised) != (room, raised):
            saved = (room, raised)
        room, raised = new_room, new_raised
    print("island")
