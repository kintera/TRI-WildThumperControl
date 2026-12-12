"""Arming checks shared by the workspace and headless tests."""
def deadman_pressed(mapping,pad):
    try:
        return pad is not None and 0<=mapping.deadman<pad.get_numbuttons() and bool(pad.get_button(mapping.deadman))
    except Exception:
        return False


def arm_blocker(mapping,pad,*,gamepad,simulation,connected,fresh,fault):
    if not simulation:
        if not connected:return 'Connect the robot or select Simulation.'
        if fault:return 'Robot fault — reset the robot before arming.'
        if not fresh:return 'Waiting for valid motor telemetry.'
    if not gamepad:return ''
    try:
        if pad is None:return 'No gamepad connected. Select Touch / keyboard or connect a gamepad.'
        raw=mapping.axes(pad)
        if raw is None or max(mapping.deadman,mapping.stop_button)>=pad.get_numbuttons():return 'Invalid controller mapping. Check Settings.'
        if mapping.stopped(pad):return 'Release the stop button.'
        if any(mapping.filtered(raw)):return 'Center the drive sticks before arming.'
        if mapping.boost(pad)>0:return 'Release the boost axis before arming.'
        if any(mapping.crawl(pad)):return 'Release the D-pad before arming.'
        if not simulation and not deadman_pressed(mapping,pad):return 'Hold the deadman button while pressing ARM.'
        return ''
    except Exception:return 'Controller unavailable. Check connection and mappings.'


def deadman_status(mapping, pad, armed):
    """Display physical button state separately from confirmed arming."""
    if pad is None:
        return 'Deadman: NO CONTROLLER', 'error'
    if not deadman_pressed(mapping, pad):
        return 'Deadman: RELEASED', 'error'
    if not armed:
        return 'Deadman: PRESSED — DISARMED', 'warn'
    return 'Deadman: PRESSED — ARMED', 'ok'
