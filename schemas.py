from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FeaturedEditorial(BaseModel):
    movie_id: int
    label: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFeaturedEditorial(BaseModel):
    movie_id: int
    label: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MovieGenreMap(BaseModel):
    movie_id: int
    genre_id: int


class ReadMovieGenreMap(BaseModel):
    movie_id: int
    genre_id: int
    class Config:
        from_attributes = True


class MovieGenres(BaseModel):
    name: str


class ReadMovieGenres(BaseModel):
    name: str
    class Config:
        from_attributes = True


class Movies(BaseModel):
    title: str
    synopsis: Optional[str]=None
    genre: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    backdrop_url: Optional[str]=None
    director: Optional[str]=None
    average_rating: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMovies(BaseModel):
    title: str
    synopsis: Optional[str]=None
    genre: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    backdrop_url: Optional[str]=None
    director: Optional[str]=None
    average_rating: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: int
    movie_id: int
    rating: int
    title: Optional[str]=None
    body: Optional[str]=None
    has_spoilers: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: int
    movie_id: int
    rating: int
    title: Optional[str]=None
    body: Optional[str]=None
    has_spoilers: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    favorite_genre: Optional[str]=None
    total_reviews: Optional[Union[int, float]]=None
    average_rating_given: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    favorite_genre: Optional[str]=None
    total_reviews: Optional[Union[int, float]]=None
    average_rating_given: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    favorite_genre: Optional[str]=None
    total_reviews: Optional[Union[int, float]]=None
    average_rating_given: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    favorite_genre: Optional[str]=None
    total_reviews: Optional[Union[int, float]]=None
    average_rating_given: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFeaturedEditorial(BaseModel):
    movie_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFeaturedEditorialId(BaseModel):
    id: str = Field(..., max_length=100)
    movie_id: Union[int, float] = Field(...)
    label: Optional[str]=None
    display_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMovieGenreMap(BaseModel):
    movie_id: Union[int, float] = Field(...)
    genre_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutMovieGenreMapId(BaseModel):
    id: str = Field(..., max_length=100)
    movie_id: Union[int, float] = Field(...)
    genre_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Union[int, float] = Field(...)
    movie_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    has_spoilers: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    movie_id: Union[int, float] = Field(...)
    rating: Union[int, float] = Field(...)
    title: Optional[str]=None
    body: Optional[str]=None
    has_spoilers: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMovieGenres(BaseModel):
    name: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutMovieGenresId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMovies(BaseModel):
    title: str = Field(..., max_length=255)
    synopsis: Optional[str]=None
    genre: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    backdrop_url: Optional[str]=None
    director: Optional[str]=None
    average_rating: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMoviesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    synopsis: Optional[str]=None
    genre: Optional[str]=None
    release_year: Optional[Union[int, float]]=None
    poster_url: Optional[str]=None
    backdrop_url: Optional[str]=None
    director: Optional[str]=None
    average_rating: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    is_featured: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFeaturedEditorialIdQueryParams(BaseModel):
    """Query parameter validation for get_featured_editorial_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFeaturedEditorialIdQueryParams(BaseModel):
    """Query parameter validation for delete_featured_editorial_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMovieGenreMapIdQueryParams(BaseModel):
    """Query parameter validation for get_movie_genre_map_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMovieGenreMapIdQueryParams(BaseModel):
    """Query parameter validation for delete_movie_genre_map_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMovieGenresIdQueryParams(BaseModel):
    """Query parameter validation for get_movie_genres_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMoviesIdQueryParams(BaseModel):
    """Query parameter validation for get_movies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMoviesIdQueryParams(BaseModel):
    """Query parameter validation for delete_movies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMovieGenresIdQueryParams(BaseModel):
    """Query parameter validation for delete_movie_genres_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
