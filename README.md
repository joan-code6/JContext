# JContext
Simple, opinionated configuration and environment management for Python.

## Quick start

Install JContext with Python 3.11 or newer.

```powershell
pip install jcontext
```

Read a variable from the environment.

```python
from jcontext import jenv

jenv("API_URL")
```

Read a variable from a `.env` file in your working directory if you haven't loaded the file yet.

```dotenv
API_URL=https://api.example.com
```

```python
from jcontext import jenv

jenv.load()
print(jenv("API_URL"))
```
