from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    favorite_genre: str = raw_data.favorite_genre
    total_reviews: Union[int, float] = raw_data.total_reviews
    average_rating_given: float = raw_data.average_rating_given
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "total_reviews": total_reviews,
        "updated_at_dt": updated_at_dt,
        "favorite_genre": favorite_genre,
        "average_rating_given": average_rating_given,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    favorite_genre: str = raw_data.favorite_genre
    total_reviews: Union[int, float] = raw_data.total_reviews
    average_rating_given: float = raw_data.average_rating_given
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "total_reviews": total_reviews,
            "updated_at_dt": updated_at_dt,
            "favorite_genre": favorite_genre,
            "average_rating_given": average_rating_given,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_featured_editorial(
    request: Request,
    db: Session,
):

    query = db.query(models.FeaturedEditorial)

    featured_editorial_all = query.all()
    featured_editorial_all = (
        [new_data.to_dict() for new_data in featured_editorial_all]
        if featured_editorial_all
        else featured_editorial_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_editorial_all": featured_editorial_all},
    }
    return res


async def get_featured_editorial_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FeaturedEditorial)
    query = query.filter(and_(models.FeaturedEditorial.id == id))

    featured_editorial_one = query.first()

    featured_editorial_one = (
        (
            featured_editorial_one.to_dict()
            if hasattr(featured_editorial_one, "to_dict")
            else vars(featured_editorial_one)
        )
        if featured_editorial_one
        else featured_editorial_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_editorial_one": featured_editorial_one},
    }
    return res


async def post_featured_editorial(
    request: Request,
    db: Session,
    raw_data: schemas.PostFeaturedEditorial,
):
    movie_id: Union[int, float] = raw_data.movie_id
    label: str = raw_data.label
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "label": label,
        "movie_id": movie_id,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_featured_editorial = models.FeaturedEditorial(**record_to_be_added)
    db.add(new_featured_editorial)
    db.commit()
    db.refresh(new_featured_editorial)
    featured_editorial_inserted_record = new_featured_editorial.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "featured_editorial_inserted_record": featured_editorial_inserted_record
        },
    }
    return res


async def put_featured_editorial_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFeaturedEditorialId,
):
    id: str = raw_data.id
    movie_id: Union[int, float] = raw_data.movie_id
    label: str = raw_data.label
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FeaturedEditorial)
    query = query.filter(and_(models.FeaturedEditorial.id == id))
    featured_editorial_edited_record = query.first()

    if featured_editorial_edited_record:
        for key, value in {
            "id": id,
            "label": label,
            "movie_id": movie_id,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(featured_editorial_edited_record, key, value)

        db.commit()

        db.refresh(featured_editorial_edited_record)

        featured_editorial_edited_record = (
            featured_editorial_edited_record.to_dict()
            if hasattr(featured_editorial_edited_record, "to_dict")
            else vars(featured_editorial_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_editorial_edited_record": featured_editorial_edited_record},
    }
    return res


async def delete_featured_editorial_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FeaturedEditorial)
    query = query.filter(and_(models.FeaturedEditorial.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        featured_editorial_deleted = record_to_delete.to_dict()
    else:
        featured_editorial_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"featured_editorial_deleted": featured_editorial_deleted},
    }
    return res


async def get_movie_genre_map(
    request: Request,
    db: Session,
):

    query = db.query(models.MovieGenreMap)

    movie_genre_map_all = query.all()
    movie_genre_map_all = (
        [new_data.to_dict() for new_data in movie_genre_map_all]
        if movie_genre_map_all
        else movie_genre_map_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genre_map_all": movie_genre_map_all},
    }
    return res


async def get_movie_genre_map_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenreMap)
    query = query.filter(and_(models.MovieGenreMap.id == id))

    movie_genre_map_one = query.first()

    movie_genre_map_one = (
        (
            movie_genre_map_one.to_dict()
            if hasattr(movie_genre_map_one, "to_dict")
            else vars(movie_genre_map_one)
        )
        if movie_genre_map_one
        else movie_genre_map_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genre_map_one": movie_genre_map_one},
    }
    return res


async def post_movie_genre_map(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovieGenreMap,
):
    movie_id: Union[int, float] = raw_data.movie_id
    genre_id: Union[int, float] = raw_data.genre_id

    record_to_be_added = {"genre_id": genre_id, "movie_id": movie_id}
    new_movie_genre_map = models.MovieGenreMap(**record_to_be_added)
    db.add(new_movie_genre_map)
    db.commit()
    db.refresh(new_movie_genre_map)
    movie_genre_map_inserted_record = new_movie_genre_map.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genre_map_inserted_record": movie_genre_map_inserted_record},
    }
    return res


async def put_movie_genre_map_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMovieGenreMapId,
):
    id: str = raw_data.id
    movie_id: Union[int, float] = raw_data.movie_id
    genre_id: Union[int, float] = raw_data.genre_id

    query = db.query(models.MovieGenreMap)
    query = query.filter(and_(models.MovieGenreMap.id == id))
    movie_genre_map_edited_record = query.first()

    if movie_genre_map_edited_record:
        for key, value in {
            "id": id,
            "genre_id": genre_id,
            "movie_id": movie_id,
        }.items():
            setattr(movie_genre_map_edited_record, key, value)

        db.commit()

        db.refresh(movie_genre_map_edited_record)

        movie_genre_map_edited_record = (
            movie_genre_map_edited_record.to_dict()
            if hasattr(movie_genre_map_edited_record, "to_dict")
            else vars(movie_genre_map_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genre_map_edited_record": movie_genre_map_edited_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    movie_id: Union[int, float] = raw_data.movie_id
    rating: Union[int, float] = raw_data.rating
    title: str = raw_data.title
    body: str = raw_data.body
    has_spoilers: Union[int, float] = raw_data.has_spoilers
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "rating": rating,
        "user_id": user_id,
        "movie_id": movie_id,
        "has_spoilers": has_spoilers,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    movie_id: Union[int, float] = raw_data.movie_id
    rating: Union[int, float] = raw_data.rating
    title: str = raw_data.title
    body: str = raw_data.body
    has_spoilers: Union[int, float] = raw_data.has_spoilers
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "rating": rating,
            "user_id": user_id,
            "movie_id": movie_id,
            "has_spoilers": has_spoilers,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def delete_movie_genre_map_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenreMap)
    query = query.filter(and_(models.MovieGenreMap.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movie_genre_map_deleted = record_to_delete.to_dict()
    else:
        movie_genre_map_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genre_map_deleted": movie_genre_map_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """wAeKk-f29K0CBb49l-PzgVUe0I5RHdZ0HnokUyi2_DI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """wAeKk-f29K0CBb49l-PzgVUe0I5RHdZ0HnokUyi2_DI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_movie_genres(
    request: Request,
    db: Session,
):

    query = db.query(models.MovieGenres)

    movie_genres_all = query.all()
    movie_genres_all = (
        [new_data.to_dict() for new_data in movie_genres_all]
        if movie_genres_all
        else movie_genres_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_all": movie_genres_all},
    }
    return res


async def get_movie_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))

    movie_genres_one = query.first()

    movie_genres_one = (
        (
            movie_genres_one.to_dict()
            if hasattr(movie_genres_one, "to_dict")
            else vars(movie_genres_one)
        )
        if movie_genres_one
        else movie_genres_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_one": movie_genres_one},
    }
    return res


async def post_movie_genres(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovieGenres,
):
    name: str = raw_data.name

    record_to_be_added = {"name": name}
    new_movie_genres = models.MovieGenres(**record_to_be_added)
    db.add(new_movie_genres)
    db.commit()
    db.refresh(new_movie_genres)
    movie_genres_inserted_record = new_movie_genres.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_inserted_record": movie_genres_inserted_record},
    }
    return res


async def put_movie_genres_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMovieGenresId,
):
    id: str = raw_data.id
    name: str = raw_data.name

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))
    movie_genres_edited_record = query.first()

    if movie_genres_edited_record:
        for key, value in {"id": id, "name": name}.items():
            setattr(movie_genres_edited_record, key, value)

        db.commit()

        db.refresh(movie_genres_edited_record)

        movie_genres_edited_record = (
            movie_genres_edited_record.to_dict()
            if hasattr(movie_genres_edited_record, "to_dict")
            else vars(movie_genres_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_edited_record": movie_genres_edited_record},
    }
    return res


async def get_movies(
    request: Request,
    db: Session,
):

    query = db.query(models.Movies)

    movies_all = query.all()
    movies_all = (
        [new_data.to_dict() for new_data in movies_all] if movies_all else movies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_all": movies_all},
    }
    return res


async def get_movies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))

    movies_one = query.first()

    movies_one = (
        (movies_one.to_dict() if hasattr(movies_one, "to_dict") else vars(movies_one))
        if movies_one
        else movies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_one": movies_one},
    }
    return res


async def post_movies(
    request: Request,
    db: Session,
    raw_data: schemas.PostMovies,
):
    title: str = raw_data.title
    synopsis: str = raw_data.synopsis
    genre: str = raw_data.genre
    release_year: Union[int, float] = raw_data.release_year
    poster_url: str = raw_data.poster_url
    backdrop_url: str = raw_data.backdrop_url
    director: str = raw_data.director
    average_rating: float = raw_data.average_rating
    review_count: Union[int, float] = raw_data.review_count
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "genre": genre,
        "title": title,
        "director": director,
        "synopsis": synopsis,
        "poster_url": poster_url,
        "is_featured": is_featured,
        "backdrop_url": backdrop_url,
        "release_year": release_year,
        "review_count": review_count,
        "created_at_dt": created_at_dt,
        "average_rating": average_rating,
    }
    new_movies = models.Movies(**record_to_be_added)
    db.add(new_movies)
    db.commit()
    db.refresh(new_movies)
    movies_inserted_record = new_movies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_inserted_record": movies_inserted_record},
    }
    return res


async def put_movies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMoviesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    synopsis: str = raw_data.synopsis
    genre: str = raw_data.genre
    release_year: Union[int, float] = raw_data.release_year
    poster_url: str = raw_data.poster_url
    backdrop_url: str = raw_data.backdrop_url
    director: str = raw_data.director
    average_rating: float = raw_data.average_rating
    review_count: Union[int, float] = raw_data.review_count
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))
    movies_edited_record = query.first()

    if movies_edited_record:
        for key, value in {
            "id": id,
            "genre": genre,
            "title": title,
            "director": director,
            "synopsis": synopsis,
            "poster_url": poster_url,
            "is_featured": is_featured,
            "backdrop_url": backdrop_url,
            "release_year": release_year,
            "review_count": review_count,
            "created_at_dt": created_at_dt,
            "average_rating": average_rating,
        }.items():
            setattr(movies_edited_record, key, value)

        db.commit()

        db.refresh(movies_edited_record)

        movies_edited_record = (
            movies_edited_record.to_dict()
            if hasattr(movies_edited_record, "to_dict")
            else vars(movies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_edited_record": movies_edited_record},
    }
    return res


async def delete_movies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Movies)
    query = query.filter(and_(models.Movies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movies_deleted = record_to_delete.to_dict()
    else:
        movies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movies_deleted": movies_deleted},
    }
    return res


async def delete_movie_genres_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MovieGenres)
    query = query.filter(and_(models.MovieGenres.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        movie_genres_deleted = record_to_delete.to_dict()
    else:
        movie_genres_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"movie_genres_deleted": movie_genres_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJsb2dhbnN0YXJrNDQ1QGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogImRlZDQ5NTFjZjhkOTRlMTdhMzRjNDI1Zjc0ODQ3MTI4IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMTQiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImRlZDQ5NTFjZjhkOTRlMTdhMzRjNDI1Zjc0ODQ3MTI4IiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzc5NDA4MzAzLCAiZXhwaXJ5X3RpbWUiOiAxNzc5NDA4MzAzffQpaQYO67EC4ac04ccfAxfDlDIR-DtfDvOZ3rEv8D_IV02AJgl3HqBVLmYzfZH5XYc5J4D5iWFOFGfFpLOakg0",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_e1bea2f79813425abf85a7554fbc8e92",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """wAeKk-f29K0CBb49l-PzgVUe0I5RHdZ0HnokUyi2_DI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
