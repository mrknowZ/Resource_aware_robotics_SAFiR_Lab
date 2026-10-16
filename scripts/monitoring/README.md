# Monitoring

`resource_logger.py` samples CPU, RAM, GPU utilisation, memory, temperature and power. Missing readings remain empty. It refuses an existing output CSV. Use `/usr/bin/python3` (psutil required). Output: `experiments/<session>/resources.csv`. The original `scripts/resource_logger.py` is a compatibility symlink.
