class JContextError(Exception):
    pass

class EnvNotFoundError(JContextError):
    pass

class ConfigNotFoundAtPath(JContextError):
    pass
