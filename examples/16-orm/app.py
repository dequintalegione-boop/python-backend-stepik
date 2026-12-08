from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import Base, Slot


def make_app(database_url: str):
    engine = create_engine(database_url)
    Base.metadata.create_all(engine)  # Only for a clean learning database.
    app = FastAPI()

    def get_session() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    @app.get('/slots/{slot_id}')
    def get_slot(slot_id: int, db: Annotated[Session, Depends(get_session)]):
        slot = db.get(Slot, slot_id)
        if slot is None:
            raise HTTPException(status_code=404, detail='Slot not found')
        return {'id': slot.id, 'title': slot.title}

    return app, engine
