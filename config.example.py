# MTProto proxy configuration example.
# Copy to config.py and edit.  Launch: start.cmd  (or: python mtprotoproxy.py config.py)

PORT = 443

# name -> secret (32 hex chars, one per user)
# Generate a new one: python -c "import secrets; print(secrets.token_hex(16))"
USERS = {
    "me": "0123456789abcdef0123456789abcdef",
}

MODES = {
    # classic: plain secret, easiest to detect
    "classic": False,
    # secure: dd-prefixed secret, harder to detect
    "secure": False,
    # tls: ee-prefixed secret, FakeTLS masquerading as HTTPS to TLS_DOMAIN
    "tls": True,
}

# Domain used by FakeTLS mode. Prefer a real, reachable domain.
TLS_DOMAIN = "www.cloudflare.com"

# Ad tag from @MTProxybot (optional, leave commented to disable)
# AD_TAG = "3c09c680b76ee91a4c25ad51f742267d"

# Per-user limits (optional)
# USER_MAX_TCP_CONNS = {"me": 8}
# USER_DATA_QUOTA  = {"me": 107374182400}
# USER_EXPIRATIONS = {"me": "01/01/2028"}

LISTEN_ADDR_IPV4 = "0.0.0.0"
LISTEN_ADDR_IPV6 = "::"

# Prometheus metrics (optional)
# METRICS_PORT = 3129
# METRICS_WHITELIST = ["127.0.0.1", "::1"]
