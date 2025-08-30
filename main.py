"""
HW3 — SQLAlchemy + SQLite (in-memory)
Пишем максимально просто и прозрачно, с комментариями «как для новичка».
"""

from sqlalchemy import (
    create_engine, String, Integer, Boolean, Numeric, ForeignKey
)
from sqlalchemy.orm import (
    sessionmaker, DeclarativeBase, Mapped, mapped_column, relationship
)

# -------------------------------------------------------------------
# БАЗОВАЯ НАСТРОЙКА ORM
# -------------------------------------------------------------------
# 1) Движок (engine) — подключение к БД. Здесь: SQLite в памяти.
#    База живет только пока работает программа. echo=True — показываем SQL.
engine = create_engine("sqlite:///:memory:", echo=True, future=True)

# 2) Фабрика сессий. Через нее создаем объекты Session для работы с БД.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

# 3) Базовый класс для декларативных моделей (SQLAlchemy 2.x стиль).
class Base(DeclarativeBase):
    pass


# -------------------------------------------------------------------
# МОДЕЛИ
# -------------------------------------------------------------------
# Задача 4: Category(id, name(100), description(255))
class Category(Base):
    __tablename__ = "categories"

    # mapped_column — правильный способ объявлять колонки в 2.x
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), default=None)

    # Обратная сторона связи: у категории может быть много продуктов.
    # back_populates связывает это поле с полем Product.category
    products: Mapped[list["Product"]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"Category(id={self.id}, name={self.name!r})"


# Задача 3 и 5: Product + внешний ключ category_id на Category
class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    # Numeric(10, 2) — до 10 цифр суммарно, 2 после запятой
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    in_stock: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Внешний ключ на categories.id
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)

    # Прямая связь к Category (объектно)
    category: Mapped[Category] = relationship(back_populates="products")

    def __repr__(self) -> str:
        return f"Product(id={self.id}, name={self.name!r}, category_id={self.category_id})"


# -------------------------------------------------------------------
# ФУНКЦИЯ ЗАПУСКА
# -------------------------------------------------------------------
def main() -> None:
    # Создаем таблицы в БД (по описанию моделей)
    Base.metadata.create_all(bind=engine)

    # Открываем сессию
    with SessionLocal() as session:
        # --- Добавим немного данных (необязательно по условию, но удобно проверить) ---
        electronics = Category(name="Electronics", description="Devices and gadgets")
        session.add(electronics)
        session.flush()  # получаем electronics.id до коммита

        phone = Product(
            name="Smartphone",
            price=699.99,
            in_stock=True,
            category_id=electronics.id,  # можно задать ИЛИ category=electronics
        )
        headphones = Product(
            name="Headphones",
            price=129.90,
            in_stock=True,
            category=electronics,        # пример привязки через сам объект
        )

        session.add_all([phone, headphones])
        session.commit()

        # --- Чтение назад (проверка, что связь работает) ---
        products = session.query(Product).all()
        for p in products:
            print(f"[OK] {p.name} | {p.price} | in_stock={p.in_stock} | category={p.category.name}")


# Точка входа
if __name__ == "__main__":
    main()
