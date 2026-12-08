from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app import make_app
from models import Slot


def test_slot_exists_and_unknown_is_not_found(tmp_path):
    path = tmp_path / 'test.db'
    app, engine = make_app(f'sqlite+pysqlite:///{path}')
    try:
        with Session(engine) as session, session.begin():
            session.add(Slot(id=1, title='Йога'))
        with TestClient(app) as client:
            response = client.get('/slots/1')
            assert response.status_code == 200
            assert response.json() == {'id': 1, 'title': 'Йога'}
            assert client.get('/slots/99').status_code == 404
            assert client.get('/slots/not-an-int').status_code == 422
    finally:
        engine.dispose()
