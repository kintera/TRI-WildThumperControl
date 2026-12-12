"""Pure differential drive mixer, independent of GUI and hardware."""
def mix(throttle, turn, limit=200):
    throttle=max(-1.,min(1.,throttle)); turn=max(-1.,min(1.,turn))
    left,right=throttle+turn,throttle-turn
    scale=max(1.,abs(left),abs(right)); limit=max(0,min(400,int(limit)))
    return round(left/scale*limit),round(right/scale*limit)

def deadzone(value, threshold=.15):
    return 0. if abs(value)<=threshold else (abs(value)-threshold)/(1-threshold)*(1 if value>0 else -1)


def tank_mix(left,right,limit=200):
    limit=max(0,min(400,int(limit)))
    return tuple(round(max(-1.,min(1.,v))*limit) for v in (left,right))


def select_drive(throttle, turn, limit, *, tank=False, crawl=(0,0), crawl_power=15, crawl_divisor=3, base_enabled=True):
    """Return target bank commands and ceiling; D-pad overrides either driving mode.

    For diagonal D-pad commands, both sides move in the same overall direction,
    but the inside/slower side is reduced to a configurable fraction of the requested
    crawl speed. Example at 15% crawl: forward-left = +5% / +15%.
    """
    if any(crawl):
        x,y=crawl
        limit=crawl_power if base_enabled else 0
        ceiling=round(limit*4)
        if not ceiling:
            return 0,0,0
        if x and y:
            if crawl_divisor not in (2,3,4):
                crawl_divisor=3
            low=round(ceiling/crawl_divisor)
            if y > 0:  # forward diagonals
                return ((low, ceiling, ceiling) if x < 0 else (ceiling, low, ceiling))
            else:      # reverse diagonals
                return ((-low, -ceiling, ceiling) if x < 0 else (-ceiling, -low, ceiling))
        return (*mix(y,x,ceiling), ceiling)
    ceiling=round(limit*4)
    commands=tank_mix(turn,throttle,ceiling) if tank else mix(throttle,turn,ceiling)
    return (*commands,ceiling)


# Coordinates are joystick hat coordinates: +X right, +Y forward.
HAT_DIRECTIONS = {
    (-1,1): ('↖','FORWARD LEFT'), (0,1): ('↑','FORWARD'), (1,1): ('↗','FORWARD RIGHT'),
    (-1,0): ('←','SPIN LEFT'), (0,0): ('•','STOP'), (1,0): ('→','SPIN RIGHT'),
    (-1,-1): ('↙','REVERSE LEFT'), (0,-1): ('↓','REVERSE'), (1,-1): ('↘','REVERSE RIGHT'),
}


def longitudinal_fraction(left, right):
    """Signed mean bank demand, in fractions of full motor power (not speed)."""
    return max(-1., min(1., (left + right) / 800.))


def gamepad_throttle_preview(mapping, raw, limit, hat, base_enabled=True):
    """Display-only mixed request, independent of arming and deadman.

    The caller must never use this result to authorize or transmit motion.
    """
    if raw is None:
        return 0.
    turn, throttle = mapping.filtered(raw)
    left, right, _ = select_drive(
        throttle, turn, limit, tank=mapping.drive_mode == 'tank',
        crawl=hat, crawl_power=mapping.crawl_power,
        crawl_divisor=mapping.crawl_divisor, base_enabled=base_enabled)
    return longitudinal_fraction(left, right)
