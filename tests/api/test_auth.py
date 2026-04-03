from typing import Union

import pytest

from entities.user import User
from utils.api.api_manager import ApiManagerAuth
import logging

logger = logging.getLogger(__name__)
MISSING = object()


class TestAuthAPIHappyPath:

    def test_create_user(self, super_admin: User, creation_user_data: dict):
        response = super_admin.api.user_api.create_user(creation_user_data).json()

        assert response.get('id') and response['id'] != '', "ID должен быть не пустым"
        assert response.get('email') == creation_user_data['email']
        assert response.get('fullName') == creation_user_data['fullName']
        assert response.get('roles', []) == creation_user_data['roles']
        assert response.get('verified') is True

    def test_get_user_by_locator(self, super_admin, creation_user_data):
        created_user_response = super_admin.api.user_api.create_user(creation_user_data).json()
        response_by_id = super_admin.api.user_api.get_user(created_user_response['id']).json()
        response_by_email = super_admin.api.user_api.get_user(creation_user_data['email']).json()

        assert response_by_id == response_by_email, "Содержание ответов должно быть идентичным"
        assert response_by_id.get('id') and response_by_id['id'] != '', "ID должен быть не пустым"
        assert response_by_id.get('email') == creation_user_data['email']
        assert response_by_id.get('fullName') == creation_user_data['fullName']
        assert response_by_id.get('roles', []) == creation_user_data['roles']
        assert response_by_id.get('verified') is True

    def test_get_user_by_id_common_user(self, common_user: User):
        # Негативный тест. Недостаточно прав для получения информации о пользователе
        common_user.api.user_api.get_user(common_user.email, expected_status=(403,))
    #
    # def test_register_and_login_user(self, api_manager_auth: ApiManagerAuth, registered_user: dict):
    #     # Регистрация и авторизация пользователя
    #     logger.info("Позитивный тест на регистрацию и авторизацию пользователя")
    #     login_data = {
    #         "email": registered_user["email"],
    #         "password": registered_user["password"]
    #     }
    #
    #     response = api_manager_auth.auth_api.login_user(login_data)
    #     response_data = response.json()
    #
    #     # Проверки
    #     assert "accessToken" in response_data, "Токен доступа отсутствует в ответе"
    #     assert response_data["user"]["email"] == registered_user["email"], "Email не совпадает"
    #
    # def test_change_user(self, admin_api: ApiManagerAuth, registered_user: dict):
    #     # Изменение пользователя
    #     logger.info("Позитивный теста. Изменение пользователя")
    #     user_id = registered_user["id"]
    #     new_verified = True
    #     new_banned = False
    #     new_data = {"verified": new_verified, "banned": new_banned}
    #
    #     response = admin_api.user_api.change_user(user_id, new_data, expected_status=(200,))
    #     response_data = response.json()
    #
    #     # Проверки
    #     assert response_data["verified"] is new_verified, "Статус верификации не изменился"
    #     assert response_data["banned"] is new_banned, "Статус banned не изменился"


# class TestAuthNegative:

    # @pytest.mark.parametrize("field_register, value_register", [
    #     ("email", "abc"),         # некорректный email
    #     ("fullName", ""),         # пустая строка
    #     ("password", MISSING)     # ключ есть, но значение None
    # ])
    # def test_negative_register(self, api_manager_auth: ApiManagerAuth, test_user: dict, field_register: str,
    #                            value_register: Union[str, None, object]):
    #     # Регистрация пользователя
    #     logger.info(f"Негативный тест. Регистрация пользователя. Проверка поля {field_register}={value_register}")
    #
    #     data = test_user.copy()
    #     if value_register is MISSING:
    #         data.pop(field_register, None)
    #     else:
    #         data[field_register] = value_register
    #
    #     expected_status = (400,)
    #     api_manager_auth.auth_api.register_user(data, expected_status)
    #
    # @pytest.mark.parametrize("field_auth, value_auth", [
    #     ("email", "abc"),  # некорректный email
    #     ("email", ""),     # пустая строка
    #     ("password", "1"), # неверный пароль
    #     ("password", "")   # пустая строка
    # ])
    # def test_negative_auth(self, api_manager_auth: ApiManagerAuth, registered_user: dict, field_auth: str,
    #                        value_auth: Union[str, None, object]):
    #     # Авторизация пользователя
    #     logger.info(f"Негативный тест. Авторизация пользователя. Проверка поля {field_auth}={value_auth}")
    #
    #     login_data = {
    #         "email": registered_user["email"],
    #         "password": registered_user["password"]
    #     }
    #
    #     if value_auth is MISSING:
    #         login_data.pop(field_auth, None)
    #     else:
    #         login_data[field_auth] = value_auth
    #
    #     expected_status = (401,)
    #
    #     api_manager_auth.auth_api.login_user(login_data, expected_status)
    #
    # def test_negative_change_user(self, api_manager_auth: ApiManagerAuth, authorized_user: dict,
    #                               registered_user: dict):
    #     # Попытка изменения пользователя без соответствующих прав
    #     logger.info("Негативный тест. Попытка изменения пользователя без соответствующих прав")
    #
    #     user_id = registered_user["id"]
    #     new_data = {"verified": True, "banned": False}
    #     api_manager_auth.user_api.change_user(user_id, new_data, expected_status=(403,))