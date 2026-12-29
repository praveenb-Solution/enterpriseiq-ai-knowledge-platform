"""Lets the rules in app/services say no, with a message that is safe to show people."""

from fastapi import Request
from fastapi.responses import JSONResponse


class Problem(Exception):
    def __init__(self, status: int, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.headers = headers


def show_problem(request: Request, problem: Problem) -> JSONResponse:
    return JSONResponse(
        {"detail": problem.message}, status_code=problem.status, headers=problem.headers
    )
