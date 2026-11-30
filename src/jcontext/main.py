import os
from ._logger import logger
from .exceptions import *

class JEnv:
    def __call__(self, var, critical=False):
        return jenv_get_env(var, critical)

    def load(self, path=None):
        if path == None:
            # later jcontext config read
            path = ".env"

        jenv_load_env_file(path)

def jenv_get_env(var, critical):
    try:
        var = os.environ[var]
    except KeyError:
        if critical:
            raise EnvNotFoundError(f"Eviroment variable {var} could not be found") from None
        else:
            logger.error("Eviroment variable '%s' could not be found", var)
        var=None
    return var

def jenv_load_env_file(path: str):
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            key, separator, value = line.partition("=")

            if not separator:
                continue

            key = key.strip()
            value = value.strip()
            os.environ[key] = value


jenv = JEnv()
