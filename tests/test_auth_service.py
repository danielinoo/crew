from unittest.mock import MagicMock, create_autospec, patch
from uuid import uuid4
from fastapi import HTTPException
import pytest
from models.user import User
from schema.all_schemas import UserInfo, UserSchema
from schema.auth_schema import SignIn
from service.auth_service import AuthService

mock_session = MagicMock()

mock_user = create_autospec(User, instance=True)
mock_user.id = uuid4()
mock_user.email = "email@email.com"
mock_user.type_user = "customer"
mock_user.is_enabled = True

mock_sign_in_input = create_autospec(SignIn)
mock_sign_in_input.email__eq = "email@email.com"
mock_sign_in_input.password = "1234567890"

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.verify_password')
def test_sign_in_successful(mock_verify_password, mock_user_repo, mock_get_session):
    """ Should return a UserSchema obj """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = mock_user
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_verify_password.return_value = True
    service = AuthService()
    result = service.sign_in(mock_sign_in_input)
    assert isinstance(result, UserSchema)
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_verify_password.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.verify_password')
def test_sign_in_user_isnone(mock_verify_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 401 when user is None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = None
    mock_user_repo.return_value = mocked_user_repo_instance
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.sign_in(mock_sign_in_input)
    assert expt.value.status_code == 401
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_verify_password.assert_not_called()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.verify_password')
def test_sign_in_wrong_password(mock_verify_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 401 when verify_password returns False """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = mock_user
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_verify_password.return_value = False
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.sign_in(mock_sign_in_input)
    assert expt.value.status_code == 401
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_verify_password.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.verify_password')
def test_sign_in_model_validation(mock_verify_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_user.type_user= "Customer"
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = mock_user
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_verify_password.return_value = True
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.sign_in(mock_sign_in_input)
    assert expt.value.status_code == 422
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_verify_password.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.verify_password')
def test_sign_in_not_enabled(mock_verify_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 401 when user.is_enabled is False """
    mock_user.is_enabled = False
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = mock_user
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_verify_password.return_value = False
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.sign_in(mock_sign_in_input)
    assert expt.value.status_code == 401
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_verify_password.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.get_password_hash')
def test_registration_successful(mock_get_hash_password, mock_user_repo, mock_get_session):
    """ Should return a UserInfo obj """
    mock_user.type_user= "customer"
    mock_user.is_enabled = True
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = None
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_get_hash_password.return_value = "mocked_hashed_pass"
    mocked_user_repo_instance.create.return_value = mock_user
    service = AuthService()
    result = service.registration("email@email.com", "password_unhashed", "customer")
    assert isinstance(result, UserInfo)
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_get_hash_password.assert_called_once()
    mocked_user_repo_instance.create.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.get_password_hash')
def test_registration_conflict(mock_get_hash_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 409 when get_by_email return an existing user """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = mock_user
    mock_user_repo.return_value = mocked_user_repo_instance
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.registration("email@email.com", "password_unhashed", "customer")
    assert expt.value.status_code == 409    
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_get_hash_password.assert_not_called()
    mocked_user_repo_instance.create.assert_not_called()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.get_password_hash')
def test_registration_typeError(mock_get_hash_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 422 when create returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = None
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_get_hash_password.return_value = "mocked_hashed_pass"
    mocked_user_repo_instance.create.return_value = None
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.registration("email@email.com", "password_unhashed", "customer")
    assert expt.value.status_code == 422    
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_get_hash_password.assert_called_once()
    mocked_user_repo_instance.create.assert_called_once()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.get_password_hash')
def test_registration_typeError_hashing(mock_get_hash_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 422 when hash_password returns None """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = None
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_get_hash_password.return_value = None
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.registration("email@email.com", "password_unhashed", "customer")
    assert expt.value.status_code == 422    
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_get_hash_password.assert_called_once()
    mocked_user_repo_instance.create.assert_not_called()

@patch('service.auth_service.db_manager.get_session')
@patch('service.auth_service.UserRepository')
@patch('service.auth_service.get_password_hash')
def test_registration_model_validation(mock_get_hash_password, mock_user_repo, mock_get_session):
    """ Should raise HTTPException 422 on model_validation """
    mock_get_session.return_value.__enter__.return_value = mock_session
    mock_user.type_user = "Admin"
    mocked_user_repo_instance = MagicMock()
    mocked_user_repo_instance.get_by_email.return_value = None
    mock_user_repo.return_value = mocked_user_repo_instance
    mock_get_hash_password.return_value = "mocked_hashed_pass"
    mocked_user_repo_instance.create.return_value = mock_user
    service = AuthService()
    with pytest.raises(HTTPException) as expt:
        service.registration("email@email.com", "password_unhashed", "customer")
    assert expt.value.status_code == 422    
    mock_get_session.assert_called_once()
    mocked_user_repo_instance.get_by_email.assert_called_once()
    mock_get_hash_password.assert_called_once()
    mocked_user_repo_instance.create.assert_called_once()
