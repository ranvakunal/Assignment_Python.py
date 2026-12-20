import time

_cached_token = None
_expires_at = 0.0
LOG_FILE = 'oauth_flow.log'


def token_endpoint(client_id, client_secret):
    if client_id == 'demo_app' and client_secret == 'demo_secret':
        now = time.time()
        token_payload = {
            'access_token': 'tok_' + str(now),
            'token_type': 'Bearer',
            'expires_in': 3,
        }
        with open(LOG_FILE, mode='a', encoding='utf-8') as lf:
            lf.write(
                f"TOKEN_ISSUED ts={now:.3f} access_token={token_payload['access_token']} expires_in={token_payload['expires_in']}\n"
            )
        return token_payload
    raise PermissionError('Invalid client_id or client_secret')


def get_profile(client_id='demo_app', client_secret='demo_secret'):
    global _cached_token, _expires_at
    if _cached_token is None or time.time() >= _expires_at:
        resp = token_endpoint(client_id, client_secret)
        _cached_token = resp['access_token']
        _expires_at = time.time() + resp['expires_in']
    return {
        'user': 'Kunal Ranva',
        'course': 'data_science',
        'used_token': _cached_token,
    }


if __name__ == '__main__':
    with open(LOG_FILE, mode='w', encoding='utf-8'):
        pass

    profile_1 = get_profile()
    print('First profile call:', profile_1)

    time.sleep(4)

    profile_2 = get_profile()
    print('Second profile call after 4s:', profile_2)

    with open(LOG_FILE, mode='r', encoding='utf-8') as lf:
        log_lines = lf.read().splitlines()
    print('oauth_flow.log line count:', len(log_lines))
    for line in log_lines:
        print(' ', line)
