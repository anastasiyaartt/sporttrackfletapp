from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_db_path():
    """Путь к БД для Android и ПК"""
    try:
        if hasattr(os, 'getuid') and os.getuid() < 10000:
            return "/data/data/com.example.sporttracker/files/workouts.db"
            # Для ПК
        return os.path.join(os.getcwd(), "workouts.db")
    except Exception as e:
        logger.error(f"Ошибка пути: {e}")
        return "workouts.db"


engine = create_engine(f'sqlite:///{get_db_path()}')
Base = declarative_base()


class Workout(Base):
    __tablename__ = 'workouts'
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    steps = Column(Integer)
    distance = Column(Float)
    date = Column(String(50))


def init_db():
    try:
        Base.metadata.create_all(engine)
        logger.info("БД инициализирована!")
    except Exception as e:
        logger.error(f"Ошибка инициализации БД: {e}")


Session = sessionmaker(bind=engine)
session = Session()


def add_workout(name: str, steps: int, distance: float, date: str):
    """Добавление тренировки с валидацией"""
    try:
        if not name or steps <= 0 or distance <= 0:
            logger.error("Некорректные данные")
            return False

        workout = Workout(
            name=name,
            steps=steps,
            distance=distance,
            date=date
        )
        session.add(workout)
        session.commit()
        logger.info(f"Сохранено: {name}, {steps} шагов, {distance} км")
        return True
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка сохранения: {e}")
        return False


def get_workouts():
    """Получение всех тренировок"""
    try:
        return session.query(Workout).order_by(Workout.date.desc()).all()
    except Exception as e:
        logger.error(f"Ошибка получения данных: {e}")
        return []


def delete_workout(workout_id: int):
    """Удаление тренировки по ID"""
    try:
        workout = session.query(Workout).get(workout_id)
        if workout:
            session.delete(workout)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка удаления: {e}")
        return False