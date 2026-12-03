"""Pet profiles (Fig. 4)."""

from __future__ import annotations

from fastapi import APIRouter, Response, UploadFile, status

from app.api.common import READ_ERRORS, WRITE_ERRORS
from app.api.deps import CurrentUser, Repos
from app.db.repositories.base import Pet, Repositories, User
from app.errors import ApiError, not_found, validation
from app.schemas import PetCreate, PetOut, PetUpdate
from app.services.presenters import pet_out

router = APIRouter(prefix="/pets", tags=["pets"])

MAX_PHOTO_BYTES = 5 * 1024 * 1024
_MAGIC = {b"\x89PNG\r\n\x1a\n": "image/png", b"\xff\xd8\xff": "image/jpeg"}


def _own(repos: Repositories, user: User, pet_id: int) -> Pet:
    pet = repos.pets.get(pet_id)
    if pet is None or pet.user_id != user.user_id:
        raise not_found("Pet", {"pet_id": pet_id})
    return pet


@router.get("", response_model=list[PetOut], responses=READ_ERRORS)
def list_pets(repos: Repos, user: CurrentUser):
    return [pet_out(p) for p in repos.pets.list_by_user(user.user_id)]


@router.post("", response_model=PetOut, status_code=status.HTTP_201_CREATED, responses=WRITE_ERRORS)
def create_pet(body: PetCreate, repos: Repos, user: CurrentUser):
    first = not repos.pets.list_by_user(user.user_id)
    monitored = body.is_monitored if body.is_monitored is not None else first
    pet = repos.pets.create(user.user_id, body.name, body.birthday, body.coat_color, monitored)
    return pet_out(pet)


@router.get("/{pet_id}", response_model=PetOut, responses=READ_ERRORS)
def get_pet(pet_id: int, repos: Repos, user: CurrentUser):
    return pet_out(_own(repos, user, pet_id))


@router.patch("/{pet_id}", response_model=PetOut, responses=WRITE_ERRORS)
def update_pet(pet_id: int, body: PetUpdate, repos: Repos, user: CurrentUser):
    _own(repos, user, pet_id)
    fields = body.model_dump(exclude_unset=True)
    if "name" in fields and fields["name"] is None:
        raise validation("validation_error", "Request is invalid",
                         [{"loc": ["body", "name"], "msg": "name cannot be null", "type": "null"}])
    if fields.get("is_monitored") is None:
        fields.pop("is_monitored", None)
    if not fields:
        return pet_out(_own(repos, user, pet_id))
    return pet_out(repos.pets.update(pet_id, **fields))


@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT, responses=READ_ERRORS)
def delete_pet(pet_id: int, repos: Repos, user: CurrentUser) -> Response:
    """Soft delete: the pet disappears from lists but its history is kept."""
    _own(repos, user, pet_id)
    repos.pets.soft_delete(pet_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{pet_id}/photo", response_model=PetOut,
             responses={**WRITE_ERRORS, 413: READ_ERRORS[404] | {"description": "Over 5 MB"},
                        415: READ_ERRORS[404] | {"description": "Not JPEG or PNG"}})
async def upload_photo(pet_id: int, file: UploadFile, repos: Repos, user: CurrentUser):
    """Multipart upload, field name `file`. JPEG or PNG, at most 5 MB."""
    _own(repos, user, pet_id)
    data = await file.read(MAX_PHOTO_BYTES + 1)
    if len(data) > MAX_PHOTO_BYTES:
        raise ApiError(413, "payload_too_large", "Photo must be 5 MB or smaller")
    content_type = next((ct for magic, ct in _MAGIC.items() if data.startswith(magic)), None)
    if content_type is None:
        raise ApiError(415, "unsupported_media_type", "Photo must be a JPEG or PNG image")
    repos.pets.save_photo(pet_id, data, content_type)
    return pet_out(_own(repos, user, pet_id))


@router.get("/{pet_id}/photo", response_class=Response, responses={
    200: {"content": {"image/png": {}, "image/jpeg": {}}}, **READ_ERRORS})
def get_photo(pet_id: int, repos: Repos, user: CurrentUser):
    _own(repos, user, pet_id)
    photo = repos.pets.load_photo(pet_id)
    if photo is None:
        raise not_found("Photo", {"pet_id": pet_id})
    data, content_type = photo
    return Response(content=data, media_type=content_type, headers={"Cache-Control": "private, max-age=60"})
