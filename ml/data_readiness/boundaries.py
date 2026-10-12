"""Identity/target/fold validation; does not assign splits or assert spatial independence."""
import math


def validate_samples(rows, metric=None, group_fields=('run_id', 'site_id')):
    if not rows:
        raise ValueError('empty samples')
    ids = set()
    for row in rows:
        for key in ('patch_id',) + tuple(group_fields):
            if key not in row or row[key] is None or not str(row[key]).strip():
                raise ValueError('missing group/sample key: ' + key)
        pid = str(row['patch_id'])
        if pid in ids:
            raise ValueError('duplicate sample ID: ' + pid)
        ids.add(pid)
        if metric is not None:
            try:
                value = float(row[metric])
            except (KeyError, TypeError, ValueError):
                raise ValueError('missing label: ' + metric) from None
            if not math.isfinite(value):
                raise ValueError('nonfinite target: ' + metric)


def validate_folds(folds):
    if not folds:
        raise ValueError('empty folds')
    names = set()
    for i, fold in enumerate(folds):
        name = fold.get('name', str(i))
        if name in names:
            raise ValueError('duplicate fold name: ' + str(name))
        names.add(name)
        parts = []
        for role in ('train_keys', 'val_keys', 'test_keys'):
            values = fold.get(role, [])
            if not values:
                raise ValueError('empty fold partition: ' + role)
            if any(v is None or not str(v).strip() for v in values):
                raise ValueError('missing group key: ' + role)
            keys = {str(v) for v in values}
            if len(keys) != len(values):
                raise ValueError('duplicate group IDs within ' + role)
            parts.append(keys)
        if any(parts[i] & parts[j] for i,j in ((0,1),(0,2),(1,2))):
            raise ValueError('train/validation/test overlap')
