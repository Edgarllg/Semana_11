# producto.py
# Clase Producto con encapsulamiento y validaciones mediante propiedades (getters/setters).
# Cumple con el requisito de exponer métodos para obtener/establecer atributos.

class Producto:
    """Modelo de un producto en inventario."""

    def __init__(self, id_: int, nombre: str, cantidad: int, precio: float) -> None:
        # Campos privados; se asignan a través de las propiedades para validar
        self._id = None
        self._nombre = None
        self._cantidad = None
        self._precio = None

        # Asignación con validación
        self.id = id_
        self.nombre = nombre
        self.cantidad = cantidad
        self.precio = precio

    # ---------- ID (solo lectura pública, clave única) ----------
    @property
    def id(self) -> int:
        """ID del producto (clave única)."""
        return self._id

    @id.setter
    def id(self, value: int) -> None:
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("ID debe ser entero")
        if value < 0:
            raise ValueError("ID no puede ser negativo")
        self._id = value

    # ---------- Nombre ----------
    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, value: str) -> None:
        if value is None:
            raise ValueError("El nombre no puede ser None")
        value = str(value).strip()
        if not value:
            raise ValueError("El nombre no puede estar vacío")
        self._nombre = value

    # ---------- Cantidad ----------
    @property
    def cantidad(self) -> int:
        return self._cantidad

    @cantidad.setter
    def cantidad(self, value: int) -> None:
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ValueError("La cantidad debe ser un entero")
        if value < 0:
            raise ValueError("La cantidad no puede ser negativa")
        self._cantidad = value

    # ---------- Precio ----------
    @property
    def precio(self) -> float:
        return self._precio

    @precio.setter
    def precio(self, value: float) -> None:
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("El precio debe ser un número")
        if value < 0:
            raise ValueError("El precio no puede ser negativo")
        self._precio = value

    # ---------- Utilidades ----------
    def to_dict(self) -> dict:
        """Serializa el producto a un dict apto para JSON."""
        return {"id": self.id, "nombre": self.nombre, "cantidad": self.cantidad, "precio": self.precio}

    @staticmethod
    def from_dict(data: dict) -> "Producto":
        """Construye un Producto desde un diccionario validando campos."""
        try:
            return Producto(data["id"], data["nombre"], data["cantidad"], data["precio"])
        except KeyError as e:
            raise ValueError(f"Falta el campo obligatorio: {e}")

    def __repr__(self) -> str:
        return f"Producto(id={self.id}, nombre='{self.nombre}', cantidad={self.cantidad}, precio={self.precio:.2f})"