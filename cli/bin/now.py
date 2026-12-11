#!/usr/bin/env /opt/homebrew/bin/python3

import logging
import sys
import time
from datetime import datetime

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger()

if __name__ == "__main__":
	now = datetime.now()
	nanos = time.time_ns() % 1_000_000_000
	logger.info(now.strftime("%Y-%m-%d_%H-%M-%S_") + f"{nanos:09d}")
