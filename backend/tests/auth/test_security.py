from uuid import uuid4

import jwt
import pytest

from app.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password, 
    verify_password,
)

def test_hash_password_does_not_store_plaintext():
    password = "my_secure_password"
    hashed_password = hash_password(password)
    assert hashed_password != password
    assert isinstance(hashed_password, str)

def test_verify_password_accepts_correct_password():
    password = "my_secure_password"
    hashed_password = hash_password(password)
    assert verify_password(password, hashed_password) is True

def test_verify_password_rejects_incorrect_password():
    hashed_password = hash_password("my_secure_password")
    assert verify_password("wrong_password", hashed_password) is False

def test_access_token_round_trip():
    user_id = uuid4()
    token = create_access_token(user_id)
    decoded_user_id = decode_access_token(token)
    assert decoded_user_id == user_id

def test_invalid_access_token_is_rejected():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("not-a-valid_token")