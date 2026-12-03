"""Username-only login (Fig. 4). No passwords yet."""

from __future__ import annotations

from fastapi import APIRouter, Request, Response, status

from app.api.common import AUTH_ERRORS, WRITE_ERRORS
from app.api.deps import Cfg, CurrentUser, Repos, request_token
from app.errors import ApiError
from app.schemas import LoginResponse, UsernameRequest, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])


def _login(request: Request, response: Response, user, cfg) -> LoginResponse:
    token = request.app.state.tokens.issue(user.user_id)
    response.set_cookie(
        cfg.session_cookie_name, token, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 30
    )
    return LoginResponse(user=UserOut.model_validate(user), token=token)


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED,
             responses=WRITE_ERRORS)
def register(body: UsernameRequest, request: Request, response: Response, repos: Repos, cfg: Cfg):
    """Create an account and log in. Only allowed once, unless multiple users are enabled."""
    if repos.users.count() > 0 and not cfg.allow_multiple_users:
        raise ApiError(409, "registration_closed", "An account already exists on this device")
    if repos.users.get_by_username(body.username):
        raise ApiError(409, "username_taken", "That username is taken", {"username": body.username})
    user = repos.users.create(body.username)
    return _login(request, response, user, cfg)


@router.post("/login", response_model=LoginResponse, responses=AUTH_ERRORS)
def login(body: UsernameRequest, request: Request, response: Response, repos: Repos, cfg: Cfg):
    user = repos.users.get_by_username(body.username)
    if user is None:
        raise ApiError(401, "unknown_user", "No account with that username", {"username": body.username})
    return _login(request, response, user, cfg)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, cfg: Cfg) -> Response:
    token = request_token(request)
    if token:
        request.app.state.tokens.revoke(token)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie(cfg.session_cookie_name)
    return response


@router.get("/me", response_model=UserOut, responses=AUTH_ERRORS)
def me(user: CurrentUser):
    return user
