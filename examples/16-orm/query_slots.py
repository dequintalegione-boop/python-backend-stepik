from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from models import Base, Slot

engine = create_engine('sqlite+pysqlite:///:memory:')
Base.metadata.create_all(engine)
with Session(engine) as session, session.begin():
    session.add_all([Slot(title='Йога'), Slot(title='Пилатес'), Slot(title='Йога')])

with Session(engine) as session:
    stmt = select(Slot).where(Slot.title == 'Йога').order_by(Slot.id)
    found = session.scalars(stmt).all()
    print(*[slot.id for slot in found])
    print(session.get(Slot, 99) is None)
