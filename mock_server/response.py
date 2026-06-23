# mock_server/response.py

from mock_server.constants import SUCCESS


def success_response(message="success", data=None):
    return {
        "code": SUCCESS,
        "message": message,
        "data": data if data is not None else {}
    }


def error_response(code, message, data=None):
    return {
        "code": code,
        "message": message,
        "data": data
    }