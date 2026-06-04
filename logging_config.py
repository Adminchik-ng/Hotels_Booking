import logging


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(filename)s:%(funcName)s() %(levelname)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
