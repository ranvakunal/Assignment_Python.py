import sys
import requests

BASE_URL = 'https://jsonplaceholder.typicode.com'


def get_json(path, params=None):
    url = path if path.startswith('http') else f"{BASE_URL}/{path.lstrip('/')}"
    resp = requests.get(url, params=params, timeout=10)
    if resp.status_code == 200:
        return resp.json()
    raise RuntimeError(f"Request failed with status code {resp.status_code} for {url}")


if __name__ == '__main__':
    try:
        todo_1 = get_json('/todos/1')
        print('GET /todos/1 succeeded:', todo_1)
    except Exception as exc:
        print('Error on /todos/1:', exc)

    try:
        todo_9999 = get_json('/todos/9999')
        print('GET /todos/9999 succeeded:', todo_9999)
    except RuntimeError as exc:
        print('Caught expected error on /todos/9999:', exc)
    except Exception as exc:
        print('Caught error on /todos/9999 (offline/network):', exc)
