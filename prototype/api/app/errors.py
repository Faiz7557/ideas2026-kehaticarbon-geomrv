"""Error shape: {"error": {"code", "message_id", "message_en"}} (TRD §7)."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ApiError(Exception):
    def __init__(self, status: int, code: str, message_id: str, message_en: str):
        self.status, self.code, self.message_id, self.message_en = status, code, message_id, message_en
        self.extra: dict = {}


def error_body(code: str, message_id: str, message_en: str) -> dict:
    return {"error": {"code": code, "message_id": message_id, "message_en": message_en}}


UNAUTHORIZED = ("unauthorized", "Silakan masuk terlebih dahulu.", "Please sign in first.")
FORBIDDEN = ("forbidden", "Peran Anda tidak diizinkan melakukan ini.", "Your role is not allowed to do this.")


def install_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(_: Request, exc: ApiError):
        body = error_body(exc.code, exc.message_id, exc.message_en)
        body["error"].update(exc.extra)
        return JSONResponse(body, status_code=exc.status)

    @app.exception_handler(RequestValidationError)
    async def _validation(_: Request, exc: RequestValidationError):
        body = error_body("validation", "Data yang dikirim tidak valid.", "The submitted data is invalid.")
        body["error"]["detail"] = exc.errors()
        return JSONResponse(body, status_code=422)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, exc: StarletteHTTPException):
        code = {404: "not_found", 405: "method_not_allowed"}.get(exc.status_code, "http_error")
        return JSONResponse(error_body(code, str(exc.detail), str(exc.detail)), status_code=exc.status_code)
