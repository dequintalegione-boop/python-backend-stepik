from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Slot(Base):
    __tablename__ = 'slots'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    bookings: Mapped[list['Booking']] = relationship(back_populates='slot')

class Booking(Base):
    __tablename__ = 'bookings'
    id: Mapped[int] = mapped_column(primary_key=True)
    slot_id: Mapped[int] = mapped_column(ForeignKey('slots.id'))
    student: Mapped[str] = mapped_column(String(100))
    slot: Mapped[Slot] = relationship(back_populates='bookings')

if __name__ == '__main__':
    engine = create_engine('sqlite+pysqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yoga = Slot(title='Йога')
        yoga.bookings.append(Booking(student='Аня'))
        session.add(yoga)
        session.commit()
        print(yoga.title, yoga.bookings[0].student)
