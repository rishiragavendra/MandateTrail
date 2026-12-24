"""Public demo mode, on only when PUBLIC_DEMO=1.

Visitors enter without a password and share one synthetic sandbox. The sandbox is
seeded at build time, and every server instance starts from that same copy. The demo
cookie is signed, so an instance that has not seen it yet can still accept it.
"""
import hashlib
import hmac
import os
import secrets
import time
from .crypto import KEYS, digest

ENABLED = os.environ.get('PUBLIC_DEMO') == '1'
EMAIL = 'admin@mandatetrail.local'
TTL_SECONDS = 28800

def _mac(value):
    # Ed25519 signatures are deterministic, so this yields one secret per key set.
    secret = hashlib.sha256(KEYS['audit'].sign(b'mandatetrail public demo cookie v1')).digest()
    return hmac.new(secret, value.encode(), hashlib.sha256).hexdigest()

def csrf_for(token): return _mac('csrf:' + token)[:32]

def new_token():
    body = f'demo.{int(time.time()) + TTL_SECONDS}.{secrets.token_urlsafe(18)}'
    return body + '.' + _mac('session:' + body)

def valid(token):
    if not ENABLED or not token.startswith('demo.'): return False
    body, _, mac = token.rpartition('.')
    if not secrets.compare_digest(mac.encode(), _mac('session:' + body).encode()): return False
    return int(body.split('.')[1]) > time.time()

def session_data(token, user_id, expires):
    return {'token_hash': digest(token), 'user_id': user_id, 'expires': expires, 'csrf': csrf_for(token)}
