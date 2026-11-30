import logging

logger = logging.getLogger("JContext")
handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter(
    "%(name)s | %(levelname)s | %(message)s"
))

logger.addHandler(handler)
logger.propagate = False
