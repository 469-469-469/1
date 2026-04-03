import logging
import os

from dotenv import load_dotenv
import random
from faker import Faker
import pytest
import requests
from requests import Session

from constants import REGISTER_ENDPOINT, BASE_URL_MOVIES, MOVIE_ENDPOINT, BASE_URL_AUTH, BASE_URL_PAYMENT, USER_ENDPOINT
from constants import Roles
from custom_requester.custom_requester import CustomRequester
from entities.user import User
from resources.user_creds import SuperAdminCreds
from utils.api.api_manager import ApiManager, ApiManagerMovies, ApiManagerAuth
from utils.data_generator import DataGenerator


faker = Faker()

# Загружаем логин пароль Администратора из .env
load_dotenv()

# ----------------------------
# Сессия и HTTP-клиенты
# ----------------------------

@pytest.fixture(scope="session")
def session():
    """Фикстура для создания HTTP-сессии."""
    http_session = requests.Session()
    yield http_session
    http_session.close()


# Для API фильмов
@pytest.fixture
def movies_requester(session: requests.Session):
    return CustomRequester(session, base_url=BASE_URL_MOVIES)

# Для Payment API
@pytest.fixture
def payment_requester(session: requests.Session):
    return CustomRequester(session, base_url=BASE_URL_PAYMENT)

# Для Auth API
@pytest.fixture
def auth_requester(session: requests.Session):
    return CustomRequester(session, base_url=BASE_URL_AUTH)



@pytest.fixture(scope="session")
def api_manager_auth(session:Session):
    """Фикстура для создания экземпляра ApiManagerAuth."""
    return ApiManagerAuth(session)


@pytest.fixture(scope="session")
def api_manager_movies(session:Session):
    """Фикстура для создания экземпляра ApiManagerMovies."""
    return ApiManagerMovies(session)


@pytest.fixture(scope="session")
def api_manager_payment(session:Session):
    """Фикстура для создания экземпляра ApiManagerPayment."""
    return ApiManagerPayment(session)

@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        session = requests.Session()
        user_session = ApiManager(session)
        user_pool.append(user_session)
        return user_session

    yield _create_user_session

    for user in user_pool:
        user.close_session()

# ----------------------------
# Данные для тестов
# ----------------------------

@pytest.fixture()
def test_user():
    """Генерация случайного пользователя для тестов."""
    random_password = DataGenerator.generate_random_password()
    return {
        "email": DataGenerator.generate_random_email(),
        "fullName": DataGenerator.generate_random_name(),
        "password": random_password,
        "passwordRepeat": random_password,
        "roles": ["USER"]
    }


@pytest.fixture(scope="function")
def creation_user_data(test_user):
    updated_data = test_user.copy()
    updated_data.update({
        "verified": True,
        "banned": False
    })
    return updated_data

@pytest.fixture()
def test_movie():
    """Генерация случайных параметров для создания фильма."""
    fake_local = Faker("ru_RU")
    return {
        "name": fake_local.sentence(nb_words=3),
        "imageUrl": f"https://{fake_local.domain_name()}/image/{fake_local.uuid4()}",
        "price": random.randint(100, 400),
        "description": fake_local.sentence(nb_words=10),
        "location": "SPB",
        "published": True,
        "genreId": random.randint(1, 4)
    }


@pytest.fixture()
def test_poster():
    """Генерация случайных параметров для просмотра афиши."""
    max_price = random.randint(400, 500)
    return {
        "pageSize": random.randint(1, 20),
        "page": random.randint(1, 5),
        "minPrice": random.randint(1, max_price - 1),
        "maxPrice": max_price,
        "locations": "MSK",
        "published": True,
        "genreId": random.randint(1, 5)
    }


@pytest.fixture()
def movie(test_movie: dict, super_admin: User):
    """Создание фильма для использования в тесте."""
    response = super_admin.api.movies_api.create_movie(test_movie)
    response_data = response.json()
    movie_created = test_movie.copy()
    movie_created["id"] = response_data["id"]

    yield movie_created
    # Удаляем тестовый фильм
    try:
        super_admin.api.user_api.delete_user(movie_created["id"])
    except Exception as e:
        logging.warning(f"Не удалось удалить тестового пользователя: {e}")


# ----------------------------
# Аутентификация
# ----------------------------

@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        ["SUPER_ADMIN"],
        new_session)

    super_admin.api.auth_api.authenticate(super_admin.creds)
    return super_admin


@pytest.fixture()
def admin_api(api_manager_auth: ApiManagerAuth, super_admin):
    """Аутентификация под админом для тестов с правами администратора."""
    api_manager_auth.auth_api.authenticate(super_admin.creds)
    return api_manager_auth


@pytest.fixture
def common_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    common_user = User(
        creation_user_data['email'],
        creation_user_data['password'],
        list(Roles.USER.value),
        new_session)

    super_admin.api.user_api.create_user(creation_user_data)
    common_user.api.auth_api.authenticate(common_user.creds)
    return common_user

@pytest.fixture()
def authorized_user(api_manager_auth: ApiManagerAuth, registered_user: dict):
    """Аутентификация зарегистрированного пользователя."""
    api_manager_auth.auth_api.authenticate(
        registered_user["email"],
        registered_user["password"]
    )
    return registered_user


# @pytest.fixture(autouse=True)
# def logout_before_test(api_manager_auth: ApiManagerAuth):
#     """Автоматический logout перед каждым тестом, только если пользователь залогинен."""
#     auth_headers = api_manager_auth.auth_api.headers
#     session_headers = getattr(api_manager_auth.session, "headers", {})
#
#     if "authorization" in auth_headers or "authorization" in session_headers:
#         api_manager_auth.auth_api.logout()

# ----------------------------
# Регистрация пользователя
# ----------------------------

@pytest.fixture()
def registered_user(auth_requester: CustomRequester, test_user: dict, super_admin: User):
    """Фикстура для регистрации и получения данных зарегистрированного пользователя."""
    response = auth_requester.send_request(
        method="POST",
        endpoint=REGISTER_ENDPOINT,
        data=test_user,
        expected_status=(201,) # Падение теста если пользователь не создан
    )
    response_data = response.json()
    registered = test_user.copy()
    registered["id"] = response_data["id"]

    yield registered
    # Удаляем тестового пользователя
    try:
        super_admin.api.user_api.delete_user(registered["id"])
    except Exception as e:
        logging.warning(f"Не удалось удалить тестового пользователя: {e}")
