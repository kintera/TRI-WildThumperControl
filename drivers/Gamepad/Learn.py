"""Capture a deliberate change relative to the inputs at Set time."""
def snapshot(pad):
    return ([pad.get_axis(i) for i in range(pad.get_numaxes())],[bool(pad.get_button(i)) for i in range(pad.get_numbuttons())])
def capture(before,after,axis):
    if axis:
        changes=[(abs(a-b),i) for i,(a,b) in enumerate(zip(before[0],after[0]))]
        delta,i=max(changes,default=(0,None));return i if delta>=.55 else None
    return next((i for i,(a,b) in enumerate(zip(before[1],after[1])) if b and not a),None)
