class CustomHTTPException(Exception):
    def __init__(self, body: dict, status_code: int = 500):
        self.body = body
        self.status_code = status_code
