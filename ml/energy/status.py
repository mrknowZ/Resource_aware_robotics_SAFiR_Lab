"""Energy validity and idle-subtraction bookkeeping; no sensor scale correction."""
import math

STATUSES = ('validated_measurement', 'terminal_VI_estimate', 'motor_proxy', 'unavailable')


def energy_record(joules, status, *, evidence=None, idle_subtracted=False):
    if status not in STATUSES:
        raise ValueError('unknown energy status')
    if status == 'validated_measurement' and not evidence:
        raise ValueError('validated energy requires independent validation evidence')
    if status == 'unavailable':
        if joules is not None:
            raise ValueError('unavailable energy cannot have a value')
    elif joules is None or not math.isfinite(joules):
        raise ValueError('energy must be finite joules')
    return dict(joules=joules, status=status, validated=status == 'validated_measurement',
                evidence=evidence, idle_subtracted=bool(idle_subtracted), unit='J')


def subtract_idle(record, idle_power_w, duration_s):
    if record['idle_subtracted']:
        raise ValueError('idle energy already subtracted')
    if record['status'] == 'unavailable':
        raise ValueError('energy unavailable')
    if not all(math.isfinite(v) and v >= 0 for v in (idle_power_w,duration_s)):
        raise ValueError('invalid idle power or duration')
    result = dict(record, joules=record['joules'] - idle_power_w * duration_s,
                  idle_subtracted=True, idle_power_w=idle_power_w, duration_s=duration_s)
    return result


def field_energy_metadata():
    return {'overall_status': 'PARTIAL', 'E_batt_J': {'status': 'terminal_VI_estimate', 'unit': 'J', 'idle_subtracted': False},
            'E_batt_drive_J': {'status': 'terminal_VI_estimate', 'unit': 'J', 'idle_subtracted': True},
            'E_motor_J': {'status': 'motor_proxy', 'unit': 'J', 'idle_subtracted': False},
            'absolute_scale_validated': False}
